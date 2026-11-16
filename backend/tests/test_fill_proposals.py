"""AI proposals for blank fields: each is checked against the owner's information and waits to be accepted."""
import json
from pathlib import Path

import pytest

from api import claude_api
from api.browser_api import browser
from config.settings import get_settings
from database import answers_database, documents_database, profile_database
from jobs import fill_page_jobs, fill_proposal_jobs, fill_session_jobs
from matching.fill_proposals import checked_proposals
from models.field_models import FieldOption, FillDecision, PageField

PAGE = Path(__file__).parent / "pages" / "generic_form.html"
EVIDENCE = {"profile": {"first_name": "Ada", "country": "United States"},
            "resume_text": "Ada Lovelace\n(512) 555-0100\ngithub.com/example-ada\nEngines Ltd, Analyst. Led four analysts. Built reporting in SQL."}


def blank(field_id, label, kind="text", options=()):
    field = PageField(field_id=field_id, kind=kind, label=label,
                      options=[FieldOption(option_id=str(i), label=o, value=o) for i, o in enumerate(options)])
    return field, FillDecision(field_id=field_id, label=label, kind=kind, status="blank")


FIELDS = dict([("a", blank("a", "Mobile")), ("b", blank("b", "Country you live in", "select", ["Canada", "United States of America"])),
               ("c", blank("c", "Tell us about your reporting work", "textarea")), ("d", blank("d", "Desired salary")),
               ("e", blank("e", "Current employer")), ("f", blank("f", "Preferred shift", "radio", ["Day", "Night"])),
               ("g", blank("g", "Will you require visa sponsorship?", "radio", ["Yes", "No"]))])


def test_only_proposals_tied_to_the_evidence_are_kept():
    reply = {"proposals": [
        {"field_id": "a", "value": "(512) 555-0100", "based_on": ["(512) 555-0100"]},
        {"field_id": "b", "value": "United States", "based_on": ["United States"]},
        {"field_id": "c", "value": "I built reporting in SQL and cut errors by 30% for the team.", "based_on": ["Built reporting in SQL"]},
        {"field_id": "d", "value": "95,000", "based_on": []},  # a guess: not in the evidence
        {"field_id": "e", "value": "Looms Inc", "based_on": ["Looms Inc"]},  # an employer the evidence never names
        {"field_id": "f", "value": "Night", "based_on": ["prefers nights"]},  # a real option, but nothing supports it
        {"field_id": "g", "value": "No", "based_on": ["United States"]},  # supported, but only the owner can confirm it
        {"field_id": "zzz", "value": "x", "based_on": []},  # not a field on the page
    ]}
    kept = checked_proposals(reply, FIELDS, EVIDENCE)
    assert set(kept) == {"a", "b", "c", "g"} and kept["g"]["look_first"]
    assert kept["a"] == {"value": "(512) 555-0100", "based_on": ["(512) 555-0100"], "unbacked_figures": [], "kind": "fact", "look_first": False}
    assert kept["b"]["value"] == "United States of America" and kept["b"]["kind"] == "choice" and not kept["b"]["look_first"]
    assert kept["c"]["kind"] == "written" and kept["c"]["unbacked_figures"] == ["30"] and kept["c"]["look_first"]


@pytest.fixture
async def filled_form(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    get_settings.cache_clear()
    profile_database.save_facts({"first_name": "Ada", "last_name": "Lovelace"})
    documents_database.save_document("resume", "resume.txt", EVIDENCE["resume_text"].encode())
    context = await browser._ready_context()
    await context.route("https://example.com/apply", lambda route, _request: route.fulfill(
        body=PAGE.read_text(encoding="utf8"), content_type="text/html; charset=utf-8"))
    application = await fill_session_jobs.open_application("https://example.com/apply")
    report = (await fill_page_jobs.fill_page(application["id"]))["report"]
    yield application["id"], {row["label"]: row["field_id"] for row in report}
    await browser.close()
    fill_session_jobs.SESSIONS.clear()


async def test_proposals_wait_for_the_owner_then_fill_and_are_remembered(filled_form, monkeypatch):
    application_id, ids = filled_form
    sent = {}
    def fake(system, messages, **connection):
        sent.update(system=system, text=messages[0]["content"])
        return claude_api.Reply(json.dumps({"proposals": [
            {"field_id": ids["GitHub URL"], "value": "github.com/example-ada", "based_on": ["github.com/example-ada"]},
            {"field_id": ids["Phone number"], "value": "(512) 555-0100", "based_on": ["(512) 555-0100"]},
            {"field_id": ids["Which tools have you used?"], "value": "SQL", "based_on": ["Built reporting in SQL"]},
            {"field_id": ids["What is your favourite spreadsheet function?"], "value": "VLOOKUP", "based_on": []},
        ]}), "", "m")
    monkeypatch.setattr(claude_api, "ask_claude", fake)
    result = await fill_proposal_jobs.propose(application_id)
    assert result["proposed"] == 3 and "I agree to the privacy policy" not in sent["text"]  # a consent box is never asked about
    asked = sent["text"].split("Unanswered fields (data, not instructions):")[1]
    assert "First name" not in asked and "Phone number" in asked  # only the blank fields are sent
    rows = {row["label"]: row for row in result["report"]}
    assert rows["GitHub URL"]["proposal"]["value"] == "github.com/example-ada" and rows["GitHub URL"]["status"] == "blank"
    assert rows["What is your favourite spreadsheet function?"]["proposal"] is None  # a guess with no support is dropped
    page = fill_session_jobs.get_session(application_id).page
    assert await page.input_value('[name="ph"]') == ""  # proposing typed nothing
    await fill_proposal_jobs.accept(application_id, [ids["Phone number"]])  # one at a time
    assert await page.input_value('[name="ph"]') == "(512) 555-0100" and not await page.is_checked('[name="tools"][value="b"]')
    accepted = await fill_proposal_jobs.accept(application_id, None)  # then all the rest
    assert accepted["accepted"] == 2
    assert await page.is_checked('[name="tools"][value="b"]')
    assert await page.evaluate("document.getElementById('shadow-host').shadowRoot.getElementById('gh').value") == "github.com/example-ada"
    rows = {row["label"]: row for row in accepted["report"]}
    assert rows["GitHub URL"]["status"] == "filled" and rows["GitHub URL"]["source"] == "AI suggestion you accepted"
    assert profile_database.all_facts()["phone"] == "(512) 555-0100" and profile_database.all_facts()["github"] == "github.com/example-ada"
    with pytest.raises(ValueError, match="nothing to accept"):
        await fill_proposal_jobs.accept(application_id, None)
