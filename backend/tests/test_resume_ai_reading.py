"""Reading a résumé with the AI assistant keeps only what the résumé itself says. No real service is called."""
import json

import pytest
from fastapi.testclient import TestClient

from api import claude_api
from config.settings import get_settings
from database import documents_database, profile_database
from ingestion.resume_ai_ingest import grounded
from main import app

client = TestClient(app, base_url="http://127.0.0.1:8765")
RESUME = """ADA LOVELACE
Austin, TX | (512) 555-0100 | ada@example.com | linkedin.com/in/example-ada
Engines Ltd — Operations Manager, June 2019 to Present
Lead four analysts supporting regional reporting.
Standardized runbooks.
Code School, Certificate in Software Engineering, 2025
"""
HONEST = {
    "facts": {"first_name": "Ada", "last_name": "Lovelace", "email": "ada@example.com", "phone": "512-555-0100",
              "city": "Austin", "state": "TX", "linkedin": "linkedin.com/in/example-ada"},
    "work_history": [{"company": "Engines Ltd", "title": "Operations Manager", "location": "", "start_date": "2019-06",
                      "end_date": "", "is_current": True, "description": "Lead four analysts supporting regional reporting.\n- Standardized runbooks."}],
    "education": [{"school": "Code School", "degree": "Certificate", "field_of_study": "Software Engineering", "end_date": "2025"}],
}


def test_what_the_resume_says_is_kept():
    found = grounded(HONEST, RESUME)
    assert found["left_out"] == 0
    shouted = grounded({**HONEST, "facts": {**HONEST["facts"], "first_name": "ADA", "last_name": "LOVELACE"}}, RESUME)
    assert (shouted["facts"]["first_name"], shouted["facts"]["last_name"]) == ("Ada", "Lovelace")  # not typed into forms in capitals
    assert found["facts"]["phone"] == "512-555-0100" and found["facts"]["linkedin"] == "https://linkedin.com/in/example-ada"
    job = found["work_history"][0]
    assert (job["company"], job["title"], job["start_date"], job["is_current"]) == ("Engines Ltd", "Operations Manager", "2019-06", True)
    assert job["description"] == "• Lead four analysts supporting regional reporting.\n• Standardized runbooks."
    assert found["education"][0]["field_of_study"] == "Software Engineering"


def test_anything_the_resume_does_not_say_is_left_out():
    invented = json.loads(json.dumps(HONEST))
    invented["facts"].update(email="other@example.com", postal_code="78701", github="github.com/made-up")
    invented["work_history"][0].update(location="Dallas, TX", start_date="2012-01",
                                       description="Lead four analysts supporting regional reporting.\nCut costs by 40%.")
    invented["work_history"].append({"company": "Imaginary Corp", "title": "Chief Wizard", "start_date": "2015", "end_date": "2019"})
    invented["education"].append({"school": "State University", "degree": "MBA", "end_date": "2010"})
    found = grounded(invented, RESUME)
    assert "email" not in found["facts"] and "postal_code" not in found["facts"] and "github" not in found["facts"]
    job = found["work_history"][0]
    assert job["location"] == "" and job["start_date"] == "" and "40%" not in job["description"]
    assert [j["company"] for j in found["work_history"]] == ["Engines Ltd"]
    assert [s["school"] for s in found["education"]] == ["Code School"]
    assert found["left_out"] >= 8


def test_the_route_returns_a_review_and_saves_nothing(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    get_settings.cache_clear()
    sent = {}
    def fake(system, messages, **connection):
        sent.update(system=system, text=messages[0]["content"])
        return claude_api.Reply("```json\n" + json.dumps(HONEST) + "\n```", "", "m")
    monkeypatch.setattr(claude_api, "ask_claude", fake)
    document = documents_database.save_document("resume", "resume.txt", RESUME.encode())
    result = client.post(f"/api/resume/{document['id']}/assistant").json()
    assert "Engines Ltd" in sent["text"] and "never add" in sent["system"]
    assert result["work_history"][0]["company"] == "Engines Ltd" and "Read by Claude" in result["warnings"][0]
    assert profile_database.all_facts() == {} and profile_database.list_entries("work_history") == []
    assert client.post("/api/resume/import", json={k: result[k] for k in ("facts", "work_history", "education")}).status_code == 200
    assert profile_database.list_entries("work_history")[0]["title"] == "Operations Manager"


def test_problems_are_reported_plainly(monkeypatch):
    document = documents_database.save_document("resume", "resume.txt", RESUME.encode())
    assert "No AI assistant is set up" in client.post(f"/api/resume/{document['id']}/assistant").json()["detail"]
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    get_settings.cache_clear()
    monkeypatch.setattr(claude_api, "ask_claude", lambda system, messages, **c: claude_api.Reply("Sure! Here you go.", "", "m"))
    assert "could not be read" in client.post(f"/api/resume/{document['id']}/assistant").json()["detail"]
    assert client.post("/api/resume/9999/assistant").status_code == 400
