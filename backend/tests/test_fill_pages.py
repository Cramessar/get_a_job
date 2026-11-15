"""Drives a real browser against saved copies of application forms, end to end."""
from pathlib import Path

import pytest

from api.browser_api import browser
from database import answers_database, applications_database, documents_database, profile_database
from jobs import fill_page_jobs, fill_session_jobs

PAGES = Path(__file__).parent / "pages"
ADDRESSES = {
    "https://example.com/apply": "generic_form.html",
    "https://job-boards.greenhouse.io/acme/jobs/1": "greenhouse_like.html",
    "https://jobs.lever.co/acme/123/apply": "lever_like.html",
}


@pytest.fixture
async def filled_vault():
    profile_database.save_facts({
        "first_name": "Ada", "last_name": "Lovelace", "email": "ada@example.com", "city": "Austin", "state": "TX",
        "country": "United States", "linkedin": "https://linkedin.com/in/ada", "github": "https://github.com/ada",
        "work_authorized": "Yes", "needs_sponsorship": "No", "gender": "Decline to answer",
        "willing_to_relocate": "Yes", "preferred_name": "Addie",
    })
    profile_database.save_entry("work_history", {"company": "Engines Ltd", "title": "Analyst", "is_current": True})
    profile_database.save_entry("education", {"school": "State University", "degree": "BS", "end_date": "2015-05"})
    answers_database.save_answer("Why do you want this job?", "I like the work.")
    answers_database.save_answer("Which tools have you used?", "Excel; SQL")
    documents_database.save_document("resume", "ada.pdf", b"%PDF-1.4 test")
    context = await browser._ready_context()
    for address, name in ADDRESSES.items():
        await context.route(address, lambda route, _request, name=name: route.fulfill(
            body=(PAGES / name).read_text(encoding="utf8"), content_type="text/html; charset=utf-8"))
    yield
    await browser.close()
    fill_session_jobs.SESSIONS.clear()


async def run(address):
    application = await fill_session_jobs.open_application(address)
    result = await fill_page_jobs.fill_page(application["id"])
    page = fill_session_jobs.get_session(application["id"]).page
    return result, {row["label"]: row for row in result["report"]}, page


async def test_generic_form(filled_vault):
    result, rows, page = await run("https://example.com/apply")
    assert rows["First name"]["status"] == "filled" and await page.input_value("#fn") == "Ada"
    assert await page.input_value('[name="ln"]') == "Lovelace"
    assert await page.input_value('[name="em"]') == "ada@example.com"
    assert rows["Phone number"]["status"] == "blank" and "Phone" in rows["Phone number"]["note"]
    assert rows["City"]["status"] == "kept" and await page.input_value("#pre") == "Already Here"
    assert await page.is_checked('[name="auth"][value="1"]')
    assert await page.input_value("#ctry") == "US"
    assert await page.input_value("#why") == "I like the work."
    assert rows["What is your favourite spreadsheet function?"]["status"] == "blank"
    assert rows["I agree to the privacy policy"]["status"] == "blank" and not await page.is_checked('[name="agree"]')
    assert rows["Which tools have you used?"]["value"] == "Excel; SQL"
    assert await page.is_checked('[name="tools"][value="b"]') and not await page.is_checked('[name="tools"][value="c"]')
    assert await page.evaluate("document.getElementById('cv').files[0].name") == "ada.pdf"
    assert await page.evaluate("document.getElementById('shadow-host').shadowRoot.getElementById('gh').value") == "https://github.com/ada"
    assert await page.frames[1].input_value("#li") == "https://linkedin.com/in/ada"
    assert await page.input_value("#where") == "Addie"  # a follow-up question that appeared mid-fill
    assert "Password" not in rows and await page.input_value('[name="pw"]') == ""
    assert await page.evaluate("window.submitted") is False
    assert result["resume_filename"] == "ada.pdf" and result["site"] == ""


async def test_typing_in_the_app_fills_the_page_and_is_remembered(filled_vault):
    result, rows, page = await run("https://example.com/apply")
    app_id = result["id"]
    await fill_page_jobs.answer_field(app_id, rows["What is your favourite spreadsheet function?"]["field_id"], "XLOOKUP", True)
    await fill_page_jobs.answer_field(app_id, rows["Phone number"]["field_id"], "555-0100", True)
    assert await page.input_value("#fav") == "XLOOKUP" and await page.input_value('[name="ph"]') == "555-0100"
    assert profile_database.all_facts()["phone"] == "555-0100"  # a profile fact goes to the profile
    assert any(a["answer"] == "XLOOKUP" for a in answers_database.list_answers())


async def test_what_the_owner_typed_on_the_page_is_learned(filled_vault):
    result, rows, page = await run("https://example.com/apply")
    await page.fill("#fav", "SUMIFS")
    await page.check('[name="agree"]')
    learned = await fill_page_jobs.learn_from_page(result["id"])
    assert fill_session_jobs.get_session(result["id"]).learning.saved >= 2
    saved = {a["question"]: a for a in answers_database.list_answers()}
    assert saved["What is your favourite spreadsheet function?"]["answer"] == "SUMIFS"
    assert saved["I agree to the privacy policy"]["answer"] == "Yes"
    assert saved["I agree to the privacy policy"]["source"] == "Automatically learned on example.com"
    again, rows, page = await run("https://example.com/apply")
    assert await page.input_value("#fav") == "SUMIFS" and await page.is_checked('[name="agree"]')


async def test_greenhouse_form(filled_vault):
    result, rows, page = await run("https://job-boards.greenhouse.io/acme/jobs/1")
    assert (result["site"], result["company"], result["role"]) == ("Greenhouse", "Acme", "Data Analyst")
    assert await page.input_value("#first_name") == "Ada" and await page.input_value("#email") == "ada@example.com"
    assert await page.evaluate("document.getElementById('resume').files[0].name") == "ada.pdf"
    assert rows["Cover Letter"]["status"] == "blank"
    assert await page.input_value("#question_1") == "https://linkedin.com/in/ada"
    shown = "el => el.closest('.select__control').querySelector('.select__single-value')?.textContent"
    assert await page.eval_on_selector("#question_2", shown) == "No"
    assert await page.eval_on_selector("#question_3", shown) == "United States"
    assert await page.eval_on_selector("#gender", shown) == "Decline To Self Identify"
    unknown = rows["Have you previously worked at or consulted for Acme?"]
    assert unknown["status"] == "blank" and await page.eval_on_selector("#question_4", shown) is None
    again = await fill_page_jobs.fill_page(result["id"])  # a second pass must not disturb chosen values
    assert {r["label"]: r["status"] for r in again["report"]}["Gender"] == "kept"


async def test_lever_form(filled_vault):
    result, rows, page = await run("https://jobs.lever.co/acme/123/apply")
    assert (result["site"], result["company"], result["role"]) == ("Lever", "Acme", "Operations Analyst")
    assert await page.input_value('[name="name"]') == "Ada Lovelace"
    assert await page.input_value('[name="org"]') == "Engines Ltd"
    assert await page.input_value("#location-input") == "Austin, TX, USA"
    assert "Austin" in await page.input_value("#selected-location")
    assert await page.evaluate("document.getElementById('resume-upload-input').files[0].name") == "ada.pdf"
    assert await page.is_checked('[name="cards[a][field0]"][value="Yes"]')
    assert await page.is_checked('[name="cards[a][field1]"][value="No"]')
    assert await page.input_value('[name="cards[b][field0]"]') == "State University"
    assert "Resume/CV" in rows and "Current location" in rows
    assert rows["What is your earliest start date?"]["status"] == "blank"
    assert rows["Why are you interested in Acme?"]["status"] == "blank"
    assert rows["Additional information"]["status"] == "blank"
    assert await page.evaluate("window.submitted") is False


async def test_closed_tab_is_reported_plainly(filled_vault):
    result, rows, page = await run("https://example.com/apply")
    await page.close()
    with pytest.raises(fill_session_jobs.SessionGone):
        await fill_page_jobs.fill_page(result["id"])
    assert applications_database.get_application(result["id"])["report"]  # the record survives
