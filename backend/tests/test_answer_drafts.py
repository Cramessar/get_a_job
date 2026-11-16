"""AI draft answers are suggestions: checked against the evidence, never typed into the page by themselves."""
import json
from pathlib import Path

import pytest

from api import claude_api
from api.browser_api import browser
from config.settings import get_settings
from database import answers_database, profile_database
from jobs import answer_draft_jobs, fill_page_jobs, fill_session_jobs
from matching.answer_draft import checked_draft, why_not

PAGE = Path(__file__).parent / "pages" / "generic_form.html"
EVIDENCE = {"work_history": [{"company": "Engines Ltd", "title": "Analyst", "description": "Led four analysts. Built reporting in SQL."}]}


def test_questions_only_the_owner_can_answer_get_no_draft():
    assert why_not("Why do you want to work on our operations team?", "textarea", "") == ""
    for question in ("What are your salary expectations?", "Will you require visa sponsorship?", "How did you hear about us?",
                     "When can you start?", "Please list two references"):
        assert "Only you know" in why_not(question, "text", ""), question
    assert "Only you know" in why_not("Preferred first name on file", "text", "preferred_name")
    assert "written answers" in why_not("Are you willing to work weekends here?", "radio", "")
    assert "too short" in why_not("Other", "text", "")


def test_a_draft_is_checked_against_the_evidence():
    reply = {"answer": "I led four analysts and cut reporting time by 35%.",
             "based_on": ["Led four analysts", "Won an award in 2020"], "missing": ""}
    draft = checked_draft(reply, EVIDENCE)
    assert draft["based_on"] == ["Led four analysts"]  # the quote that is not in the evidence is dropped
    assert draft["unbacked_figures"] == ["35"]  # a figure the evidence never mentions is called out
    assert checked_draft({"answer": "", "missing": "No leadership examples."}, EVIDENCE) == \
        {"answer": "", "based_on": [], "unbacked_figures": [], "missing": "No leadership examples."}


@pytest.fixture
async def open_form(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    get_settings.cache_clear()
    profile_database.save_facts({"first_name": "Ada"})
    profile_database.save_entry("work_history", EVIDENCE["work_history"][0])
    context = await browser._ready_context()
    await context.route("https://example.com/apply", lambda route, _request: route.fulfill(
        body=PAGE.read_text(encoding="utf8"), content_type="text/html; charset=utf-8"))
    application = await fill_session_jobs.open_application("https://example.com/apply")
    report = (await fill_page_jobs.fill_page(application["id"]))["report"]
    yield application["id"], {row["label"]: row["field_id"] for row in report}
    await browser.close()
    fill_session_jobs.SESSIONS.clear()


async def test_a_draft_is_returned_but_nothing_is_typed_or_saved(open_form, monkeypatch):
    application_id, fields = open_form
    sent = {}
    def fake(system, messages, **connection):
        sent.update(system=system, text=messages[0]["content"])
        return claude_api.Reply(json.dumps({"answer": "I use SQL to build reporting.", "based_on": ["Built reporting in SQL"], "missing": ""}), "", "m")
    monkeypatch.setattr(claude_api, "ask_claude", fake)
    draft = answer_draft_jobs.draft_answer(application_id, fields["What is your favourite spreadsheet function?"])
    assert draft["answer"] == "I use SQL to build reporting." and draft["based_on"] == ["Built reporting in SQL"]
    assert "Engines Ltd" in sent["text"] and "favourite spreadsheet function" in sent["text"] and "Do not invent" in sent["system"]
    page = fill_session_jobs.get_session(application_id).page
    assert await page.input_value("#fav") == "" and answers_database.list_answers() == []
    with pytest.raises(ValueError, match="Only you know"):
        answer_draft_jobs.draft_answer(application_id, fields["Phone number"])
    with pytest.raises(ValueError, match="written answers"):
        answer_draft_jobs.draft_answer(application_id, fields["Are you legally authorized to work in this country?"])
    with pytest.raises(KeyError):
        answer_draft_jobs.draft_answer(application_id, "no-such-field")


def test_a_quote_at_the_start_of_a_line_is_still_found():
    evidence = {"resume_text": "Ada Lovelace\ngithub.com/example-ada\nLed 4 analysts."}
    draft = checked_draft({"answer": "I led 4 analysts.", "based_on": ["github.com/example-ada", "Led 4 analysts."]}, evidence)
    assert draft["based_on"] == ["github.com/example-ada", "Led 4 analysts."] and draft["unbacked_figures"] == []
