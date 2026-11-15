from matching.fill_plan import plan_field
from matching.profile_values import profile_values
from models.field_models import FieldOption, PageField
from normalization.label_normalize import clean_label

VALUES = profile_values(
    {"first_name": "Ada", "last_name": "Lovelace", "email": "ada@example.com", "city": "Austin", "state": "TX",
     "work_authorized": "Yes", "country": "United States"},
    [{"company": "Past Co", "title": "Analyst", "is_current": 0}],
    [{"school": "State U", "degree": "BS", "field_of_study": "Math", "end_date": "2015-05"}],
)
DOCUMENTS = {"resume": {"filename": "ada.pdf", "path": "/files/ada.pdf"}}
ANSWERS = [{"question": "Why us?", "question_norm": clean_label("Why us?"), "answer": "The mission."}]


def field(label, kind="text", **more):
    return PageField(field_id="x", kind=kind, label=label, **more)


def choices(*labels):
    return [FieldOption(option_id=str(i), label=label, value=label) for i, label in enumerate(labels)]


def plan(page_field, **more):
    return plan_field(page_field, VALUES, ANSWERS, DOCUMENTS, **more)


def test_derived_facts():
    assert VALUES["full_name"] == "Ada Lovelace" and VALUES["location"] == "Austin, TX"
    assert VALUES["graduation_year"] == "2015"
    assert "current_company" not in VALUES  # no job is marked current, so it is unknown, not guessed


def test_profile_fact_fills_a_text_field():
    result = plan(field("Email *"))
    assert (result.action, result.value, result.source) == ("fill", "ada@example.com", "Profile: Email")


def test_known_fact_with_no_saved_value_stays_blank():
    result = plan(field("Phone"))
    assert result.action == "blank" and "Phone" in result.note


def test_field_that_already_has_a_value_is_kept():
    assert plan(field("Email", current_value="other@example.com")).action == "keep"


def test_saved_answer_fills_on_exact_wording_and_only_suggests_on_similar():
    assert plan(field("why us", "textarea")).value == "The mission."
    answers = [{"question": "Are you open to working in person?", "question_norm": "are you open to working in person", "answer": "Yes"}]
    similar = plan_field(field("Are you open to working in person three days?"), {}, answers, {})
    assert similar.action == "check" and similar.suggestion.answer == "Yes" and similar.value == ""


def test_choice_fields_pick_the_matching_choice_or_flag():
    radio = field("Are you legally authorized to work here?", "radio", options=choices("Yes", "No"))
    assert plan(radio).chosen[0].label == "Yes"
    select = field("Country", "select", options=choices("Select...", "Canada", "United States of America"))
    assert plan(select).value == "United States of America"
    odd = field("Country", "select", options=choices("North America", "Europe"))
    assert plan(odd).action == "check"


def test_single_checkbox_is_ticked_only_by_a_saved_yes():
    box = field("I agree to the privacy policy", "checkbox")
    assert plan(box).action == "blank"
    assert plan(box, typed_answer="Yes").action == "fill"
    assert plan(box, typed_answer="No").action == "blank"


def test_file_fields():
    assert plan(field("Resume/CV", "file")).file_path == "/files/ada.pdf"
    assert "cover letter" in plan(field("Cover Letter", "file")).note
    assert plan(field("Attach", "file")).action == "blank"
    assert plan(field("Attach", "file"), site_key="document:resume").action == "fill"
    assert plan(field("Resume", "file", current_value="already-selected.pdf")).action == "keep"


def test_site_key_beats_the_label():
    assert plan(field("Attach here", html_id="first_name"), site_key="first_name").value == "Ada"
