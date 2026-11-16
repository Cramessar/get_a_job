"""AI suggestions, drafts and owner answers for pages filled through the browser extension. The AI is a stand-in."""
import json

import pytest
from fastapi.testclient import TestClient

from api import claude_api
from config.settings import DEVELOPMENT_EXTENSION_ID, get_settings
from database import answers_database, documents_database, profile_database
from main import app

client = TestClient(app, base_url="http://127.0.0.1:8765", headers={"origin": f"chrome-extension://{DEVELOPMENT_EXTENSION_ID}"})
URL = "https://example.com/apply"
RESUME = "Ada Lovelace\n(512) 555-0100\nEngines Ltd, Analyst. Led four analysts. Built reporting in SQL."
FIELDS = [
    {"field_id": "f1", "kind": "text", "label": "First name"},
    {"field_id": "f2", "kind": "text", "label": "Phone number"},
    {"field_id": "f3", "kind": "checkbox_group", "label": "Which tools have you used?",
     "options": [{"option_id": "o1", "label": "Excel"}, {"option_id": "o2", "label": "SQL"}]},
    {"field_id": "f4", "kind": "textarea", "label": "Why do you want to work on our reporting team?"},
    {"field_id": "f5", "kind": "text", "label": "Desired salary"},
]


@pytest.fixture
def filled(monkeypatch):
    """A page already filled once: first name filled, the rest left blank. Claude is the assistant in use."""
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    get_settings.cache_clear()
    profile_database.save_facts({"first_name": "Ada"})
    documents_database.save_document("resume", "resume.txt", RESUME.encode())
    return client.post("/api/extension/plan", json={"url": URL, "fields": FIELDS}).json()["application"]


def reply_with(monkeypatch, body):
    sent = {}
    def fake(system, messages, **connection):
        sent.update(system=system, text=messages[0]["content"])
        return claude_api.Reply(json.dumps(body), "", "m")
    monkeypatch.setattr(claude_api, "ask_claude", fake)
    return sent


def test_hello_says_which_assistant_is_in_use(filled):
    assert client.get("/api/extension/hello").json()["assistant"]["kind"] == "anthropic"


def test_suggestions_are_checked_and_attached_to_the_blank_fields(filled, monkeypatch):
    sent = reply_with(monkeypatch, {"proposals": [
        {"field_id": "f2", "value": "(512) 555-0100", "based_on": ["(512) 555-0100"]},
        {"field_id": "f3", "value": "SQL", "based_on": ["Built reporting in SQL"]},
        {"field_id": "f5", "value": "95,000", "based_on": []},  # a guess: dropped
    ]})
    result = client.post("/api/extension/suggest", json={"application_id": filled["id"], "url": URL, "fields": FIELDS}).json()
    assert (result["proposed"], result["asked"]) == (2, 4)  # first name was already filled, so it is not asked about
    rows = {row["field_id"]: row for row in result["application"]["report"]}
    assert rows["f2"]["proposal"]["value"] == "(512) 555-0100" and rows["f3"]["proposal"]["kind"] == "choice"
    assert rows["f5"]["proposal"] is None and rows["f2"]["status"] == "blank"  # nothing is filled by suggesting
    assert "First name" not in sent["text"].split("Unanswered fields")[1]


def test_a_draft_is_made_for_a_written_question_only(filled, monkeypatch):
    reply_with(monkeypatch, {"answer": "I built reporting in SQL for four analysts.", "based_on": ["Built reporting in SQL"], "missing": ""})
    draft = client.post("/api/extension/draft", json={"application_id": filled["id"], "field": FIELDS[3]}).json()
    assert draft["answer"].startswith("I built reporting") and draft["based_on"] == ["Built reporting in SQL"]
    refused = client.post("/api/extension/draft", json={"application_id": filled["id"], "field": FIELDS[4]})
    assert refused.status_code == 400 and "Only you know" in refused.json()["detail"]


def test_an_answer_becomes_steps_and_is_saved_only_once_the_page_took_it(filled):
    steps = client.post("/api/extension/answer", json={"application_id": filled["id"], "url": URL, "fields": FIELDS,
                                                       "answers": {"f2": "512-555-0100", "f3": "SQL"}}).json()["steps"]
    assert {s["field_id"] for s in steps} == {"f2", "f3"} and next(s for s in steps if s["field_id"] == "f3")["option_ids"] == ["o2"]
    assert profile_database.all_facts().get("phone") is None  # not saved before the page accepted it
    after = client.post("/api/extension/outcomes", json={
        "application_id": filled["id"], "source": "accepted", "fields": FIELDS, "answered": {"f2": "512-555-0100", "f3": "SQL"},
        "outcomes": [{"field_id": "f2", "worked": True}, {"field_id": "f3", "worked": False, "note": "The page did not accept the tick."}]}).json()
    rows = {row["field_id"]: row for row in after["report"]}
    assert rows["f2"]["status"] == "filled" and rows["f2"]["source"] == "AI suggestion you accepted"
    assert rows["f3"]["status"] == "check" and profile_database.all_facts()["phone"] == "512-555-0100"
    assert not any(a["question"] == "Which tools have you used?" for a in answers_database.list_answers())


def test_problems_are_plain(filled, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY")
    get_settings.cache_clear()
    no_ai = client.post("/api/extension/suggest", json={"application_id": filled["id"], "url": URL, "fields": FIELDS})
    assert no_ai.status_code == 400 and "No AI assistant is set up" in no_ai.json()["detail"]
    assert client.post("/api/extension/suggest", json={"application_id": 999, "url": URL, "fields": FIELDS}).status_code == 404
