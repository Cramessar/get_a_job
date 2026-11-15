"""Real Chromium regression tests for edits made inside the application window."""
import asyncio
import pytest
from api.browser_api import browser
from database import answers_database, profile_database
from jobs import fill_page_jobs, fill_session_jobs
from tests.test_fill_pages import PAGES, filled_vault


@pytest.fixture
async def learning_session(filled_vault):
    context = await browser._ready_context()
    await context.route('https://example.com/next', lambda route: route.fulfill(
        body=(PAGES / 'learning_form.html').read_text(), content_type='text/html'))
    application = await fill_session_jobs.open_application('https://example.com/next')
    return fill_session_jobs.get_session(application['id'])


async def settle(session):
    await session.learning.flush()
    assert not session.learning.error


async def test_type_before_first_fill_then_reuse_without_manual_save(learning_session):
    session = learning_session
    await session.page.fill('#phone', '555-0100')
    await session.page.fill('#tools', 'SUMIFS')
    await asyncio.sleep(0.8)  # automatic persistence, not the manual save endpoint
    assert profile_database.all_facts()['phone'] == '555-0100'
    assert any(a['answer'] == 'SUMIFS' for a in answers_database.list_answers())
    next_app = await fill_session_jobs.open_application('https://example.com/next')
    await fill_page_jobs.fill_page(next_app['id'])
    next_page = fill_session_jobs.get_session(next_app['id']).page
    assert await next_page.input_value('#tools') == 'SUMIFS'
    assert await next_page.input_value('#phone') == '555-0100'
    assert await next_page.evaluate('window.submitted') is False


async def test_correction_is_saved_but_automation_defaults_and_secrets_are_not(learning_session):
    session = learning_session
    await fill_page_jobs.fill_page(session.application_id)
    assert session.learning.saved == 0
    await session.page.fill('#phone', '555-0101')
    await session.page.fill('#pw', 'test password')
    await session.page.fill('#otp', '123456')
    await settle(session)
    assert profile_database.all_facts()['phone'] == '555-0101'
    questions = {a['question'] for a in answers_database.list_answers()}
    assert not questions & {'Password', 'Verification code', 'Untouched site default'}


async def test_select_radio_checkbox_and_first_select_option_are_learned(learning_session):
    session = learning_session
    await session.page.locator('#choice').focus()
    await session.page.locator('#choice').press('ArrowDown')
    await session.page.locator('#choice').press('ArrowUp')
    assert await session.page.input_value('#choice') == 'day'
    await session.page.check('[name=sheet][value=no]')
    await session.page.check('#contact')
    await session.page.uncheck('#contact')
    await settle(session)
    saved = {a['question']: a['answer'] for a in answers_database.list_answers()}
    assert saved['Preferred shift'] == 'Day'
    assert saved['Do you enjoy spreadsheets?'] == 'No'
    assert saved['May we contact you?'] == 'No'


async def test_navigation_preserves_last_edit_and_installs_on_next_page(learning_session):
    session = learning_session
    await session.page.fill('#tools', 'XLOOKUP')
    await session.page.click('#next')
    await session.page.fill('#phone', '555-0102')
    await settle(session)
    assert any(a['answer'] == 'XLOOKUP' for a in answers_database.list_answers())
    assert profile_database.all_facts()['phone'] == '555-0102'


async def test_iframes_shadow_dom_and_popup_edits_are_learned(learning_session):
    session = learning_session
    await session.page.frames[1].fill('#portfolio', 'https://example.com/ada')
    await session.page.locator('#shadow').locator('input').fill('Addie')
    async with session.page.expect_popup() as opened:
        await session.page.evaluate("window.open('https://example.com/next')")
    popup = await opened.value
    await popup.wait_for_load_state('load')
    for _ in range(40):
        if await popup.evaluate('Boolean(window.__gajLearning)'):
            break
        await asyncio.sleep(0.025)
    await popup.fill('#phone', '555-0103')
    await settle(session)
    facts = profile_database.all_facts()
    assert facts['portfolio'] == 'https://example.com/ada' and facts['preferred_name'] == 'Addie'
    assert facts['phone'] == '555-0103'


async def test_scoped_and_repeated_answers_do_not_leak_to_another_application(learning_session):
    session = learning_session
    await session.page.fill('#specific', 'A role-specific answer.')
    await session.page.fill('#first', 'Engines Ltd')
    await session.page.fill('#second', 'Example Lab')
    await settle(session)
    next_app = await fill_session_jobs.open_application('https://example.com/next')
    await fill_page_jobs.fill_page(next_app['id'])
    page = fill_session_jobs.get_session(next_app['id']).page
    assert await page.input_value('#specific') == ''
    assert await page.input_value('#first') == '' and await page.input_value('#second') == ''
    # Each repeated employer has its own record; neither overwrites current-company data.
    saved = [a for a in answers_database.list_answers() if a['question'] == 'Company']
    assert len(saved) == 2 and {a['answer'] for a in saved} == {'Engines Ltd', 'Example Lab'}


async def test_pause_and_resume_learning(learning_session):
    session = learning_session
    await session.page.fill('#tools', 'Original answer')
    await settle(session)
    await session.learning.set_enabled(False)
    await session.page.fill('#tools', 'Do not save')
    await settle(session)
    assert not any(a['answer'] == 'Do not save' for a in answers_database.list_answers())
    await session.learning.set_enabled(True)
    await session.page.click('#phone')
    await settle(session)
    assert not any(a['answer'] == 'Do not save' for a in answers_database.list_answers())
    await session.page.fill('#tools', 'SUMIFS')
    await settle(session)
    assert any(a['answer'] == 'SUMIFS' for a in answers_database.list_answers())


async def test_button_combobox_is_captured_and_reused(learning_session):
    session = learning_session
    await session.page.click('#schedule')
    await session.page.get_by_role('option', name='Flexible', exact=True).click()
    await asyncio.sleep(0.1)
    await settle(session)
    assert any(a['question'] == 'Work schedule' and a['answer'] == 'Flexible' for a in answers_database.list_answers())
    next_app = await fill_session_jobs.open_application('https://example.com/next')
    report = await fill_page_jobs.fill_page(next_app['id'])
    assert await fill_session_jobs.get_session(next_app['id']).page.locator('#schedule').inner_text() == 'Flexible', report['report']


async def test_search_dropdown_saves_selected_label_not_search_text(filled_vault):
    application = await fill_session_jobs.open_application('https://job-boards.greenhouse.io/acme/jobs/1')
    session = fill_session_jobs.get_session(application['id'])
    await session.page.click('#question_4')
    await session.page.fill('#question_4', 'N')
    await asyncio.sleep(0.8)
    assert not any(a['answer'] == 'N' for a in answers_database.list_answers())
    await session.page.get_by_role('option', name='No', exact=True).click()
    await asyncio.sleep(0.1)
    await settle(session)
    saved = next(a for a in answers_database.list_answers() if 'previously worked' in a['question'])
    assert saved['answer'] == 'No' and saved['scope'] == f"application:{application['id']}"


async def test_immediate_tab_close_does_not_lose_the_last_answer(learning_session):
    session = learning_session
    await session.page.fill('#tools', 'XLOOKUP')
    await session.page.close()
    await asyncio.sleep(0.8)
    assert any(a['answer'] == 'XLOOKUP' for a in answers_database.list_answers())
