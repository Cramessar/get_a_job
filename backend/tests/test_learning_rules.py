"""Automatic learning separates reusable facts from application-specific answers."""
from database import answers_database, profile_database
from matching.learning_rules import remember_field
from models.field_models import PageField


def field(label, value, **kwargs):
    return PageField(field_id='test', kind='text', label=label, current_value=value, **kwargs)


def test_known_fact_and_unknown_answer_are_saved_without_a_fill_report():
    remember_field(field('Mobile number', '555-0100'), 10, 'https://example.com/apply')
    remember_field(field('Favourite spreadsheet function', 'SUMIFS'), 10, 'https://example.com/apply')
    assert profile_database.all_facts()['phone'] == '555-0100'
    saved = answers_database.for_application(11)
    assert next(a for a in saved if a['question'] == 'Favourite spreadsheet function')['answer'] == 'SUMIFS'


def test_company_answers_and_repeated_fields_stay_with_the_application():
    remember_field(field('Why do you want this role?', 'I like the work.'), 10, 'https://example.com/apply')
    remember_field(field('Company', 'Engines Ltd', context_key='1'), 10, 'https://example.com/apply')
    remember_field(field('Company', 'Example Lab', context_key='2'), 10, 'https://example.com/apply')
    assert len(answers_database.for_application(10)) == 3
    assert answers_database.for_application(11) == []
    assert profile_database.all_facts() == {}


def test_secrets_and_empty_values_are_not_saved():
    for label, value, kwargs in [('Password', 'secret', {'input_type':'password'}),
                                 ('Verification code', '123456', {}), ('Social security number', 'test', {}),
                                 ('Email', '', {})]:
        assert remember_field(field(label, value, **kwargs), 10, 'https://example.com/apply') is None
    assert answers_database.list_answers() == [] and profile_database.all_facts() == {}


def test_correction_updates_one_answer_and_blank_does_not_erase_it():
    remember_field(field('Favourite spreadsheet function', 'SUM'), 10, 'https://example.com/apply')
    remember_field(field('Favourite spreadsheet function', 'SUMIFS'), 10, 'https://example.com/apply')
    remember_field(field('Favourite spreadsheet function', ''), 10, 'https://example.com/apply')
    saved = answers_database.list_answers()
    assert len(saved) == 1 and saved[0]['answer'] == 'SUMIFS'


def test_editing_scoped_answer_keeps_its_scope():
    row = answers_database.save_answer('Why this job?', 'First draft', scope='application:10')
    answers_database.update_answer(row['id'], 'Why this job?', 'Edited draft')
    assert answers_database.for_application(11) == []
    assert answers_database.for_application(10)[0]['answer'] == 'Edited draft'


def test_migration_preserves_existing_answer_ids(tmp_path):
    import sqlite3
    from config.settings import get_settings
    settings = get_settings()
    settings.data_dir.mkdir(parents=True)
    with sqlite3.connect(settings.database_path) as db:
        db.execute('''CREATE TABLE answers (id INTEGER PRIMARY KEY AUTOINCREMENT,
                   question TEXT NOT NULL, question_norm TEXT NOT NULL UNIQUE, answer TEXT NOT NULL,
                   source TEXT NOT NULL DEFAULT '', updated_at TEXT NOT NULL)''')
        db.execute("INSERT INTO answers VALUES (7, 'Favourite tool', 'favourite tool', 'SQL', 'Typed in the app', '2026-01-01')")
    rows = answers_database.list_answers()
    assert rows[0]['id'] == 7 and rows[0]['answer'] == 'SQL' and rows[0]['scope'] == ''
    answers_database.save_answer('Favourite tool', 'Excel', scope='application:10')
    assert len(answers_database.list_answers()) == 2
    assert answers_database.for_application(10)[0]['answer'] == 'Excel'
    assert answers_database.for_application(11)[0]['answer'] == 'SQL'


def test_phone_country_code_is_reusable_across_known_label_wordings():
    remember_field(field('Country Phone Code', '1'), 10, 'https://example.com/apply')
    from matching.fill_plan import plan_field
    plan = plan_field(field('Dialing code', ''), profile_database.all_facts(), [], {})
    assert plan.action == 'fill' and plan.value == '1'


def test_unchecking_every_choice_does_not_reuse_the_previous_selection():
    from matching.fill_plan import plan_field
    group = PageField(field_id='group', kind='checkbox_group', label='Favourite tools', current_value='SQL')
    remember_field(group, 10, 'https://example.com/apply')
    cleared = group.model_copy(update={'current_value': ''})
    remember_field(cleared, 10, 'https://example.com/apply')
    plan = plan_field(cleared, {}, answers_database.for_application(11), {})
    assert plan.action == 'blank' and not plan.chosen


def test_an_edit_on_the_page_never_replaces_a_profile_fact():
    profile_database.save_facts({'first_name': 'Ada', 'email': 'ada@example.com'})
    referee = remember_field(field('First name', 'Bob'), 10, 'https://example.com/apply/references')
    login = remember_field(field('Email', 'login-only@example.com'), 10, 'https://accounts.example.com/signin')
    assert profile_database.all_facts() == {'first_name': 'Ada', 'email': 'ada@example.com'}
    assert referee['destination'] == 'This application' and referee['kept_profile'] == 'Ada'
    assert login['kept_profile'] == 'ada@example.com'
    mine = {a['question']: a['answer'] for a in answers_database.for_application(10)}
    assert mine == {'First name': 'Bob', 'Email': 'login-only@example.com'}  # still remembered for this application
    assert answers_database.for_application(11) == []
    same = remember_field(field('First name', 'Ada'), 10, 'https://example.com/apply')
    assert same['destination'] == 'Profile' and not same['changed'] and 'kept_profile' not in same


def test_voluntary_disclosures_are_not_saved_to_profile_by_watching_the_page():
    watched = remember_field(field('Gender', 'Female'), 10, 'https://example.com/apply')
    assert watched['destination'] == 'This application' and profile_database.all_facts() == {}
    assert answers_database.for_application(11) == []
    typed = remember_field(field('Veteran status', 'Not a veteran'), 10, 'https://example.com/apply', source='Typed in the app')
    assert typed['destination'] == 'Profile' and profile_database.all_facts() == {'veteran_status': 'Not a veteran'}


def test_private_words_match_whole_words_only():
    from matching.learning_rules import private_field
    for harmless in ('businessName', 'addressName', 'classNumber', 'business_name'):
        assert not private_field(field('Business name', 'Engines Ltd', html_id=harmless)), harmless
    for secret in ('applicantSsn', 'applicant_ssn', 'socialSecurityNumber', 'card-number', 'cvv'):
        assert private_field(field('Number', '1', html_id=secret)), secret
    assert remember_field(field('Business name', 'Engines Ltd', html_id='businessName'), 10, 'https://example.com/a')


def test_date_of_birth_is_never_learned():
    for label, html_id in [('Date of birth', ''), ('Birth date', ''), ('DOB', ''), ('Birthday', ''), ('Date', 'dateOfBirth')]:
        assert remember_field(field(label, '1990-01-01', html_id=html_id), 10, 'https://example.com/apply') is None, label
    assert answers_database.list_answers() == []
    assert remember_field(field('Date available to start', '2027-01-04'), 10, 'https://example.com/apply')  # other dates still are
