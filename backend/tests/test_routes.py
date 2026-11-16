from fastapi.testclient import TestClient

from main import app

client = TestClient(app, base_url="http://127.0.0.1:8765")


def test_profile_round_trip_ignores_unknown_and_derived_facts():
    saved = client.put("/api/profile/facts", json={"email": "a@example.com", "full_name": "X", "made_up": "y"}).json()
    assert saved == {"email": "a@example.com"}
    profile = client.get("/api/profile").json()
    assert "full_name" not in [box["key"] for box in profile["catalog"]]
    jobs = client.post("/api/profile/work_history", json={"company": "Acme", "is_current": True}).json()
    assert jobs[0]["company"] == "Acme"
    assert client.post("/api/profile/facts2", json={}).status_code == 404


def test_answers_and_documents():
    assert client.post("/api/answers", json={"question": "Why us?", "answer": ""}).status_code == 400
    assert len(client.post("/api/answers", json={"question": "Why us?", "answer": "Mission"}).json()) == 1
    listed = client.post("/api/documents", data={"kind": "resume"}, files={"file": ("cv.pdf", b"pdf")}).json()
    assert listed[0]["filename"] == "cv.pdf" and listed[0]["is_default"] == 1
    assert client.post("/api/documents", data={"kind": "selfie"}, files={"file": ("a.png", b"x")}).status_code == 400


def test_fill_refuses_bad_addresses_and_closed_sessions():
    assert client.post("/api/fill/open", json={"url": "file:///etc/passwd"}).status_code == 400
    assert client.post("/api/fill/999/fill").status_code == 409


def test_other_websites_are_turned_away():
    assert client.get("/api/profile", headers={"origin": "https://evil.example"}).status_code == 403
    assert client.get("/api/profile", headers={"host": "evil.example"}).status_code == 403
    assert client.get("/api/profile", headers={"origin": "http://localhost:5173"}).status_code == 200


def test_status_reports_the_browser_screen_port_only_in_the_container(monkeypatch):
    from config.settings import get_settings
    assert client.get("/api/status").json() == {"browser_view_port": None, "browser": "own"}
    monkeypatch.setenv("GAJ_BROWSER_VIEW_PORT", "6080")
    get_settings.cache_clear()
    assert client.get("/api/status").json()["browser_view_port"] == 6080


def test_skill_upload_and_copying_contact_details_never_overwrites():
    from tests.skill_sample import skill_bytes
    assert client.get("/api/skill").json()["loaded"] is False
    assert client.post("/api/skill", files={"file": ("s.json", b"{}")}).status_code == 400
    summary = client.post("/api/skill", files={"file": ("s.json", skill_bytes())}).json()
    assert summary["loaded"] and summary["candidate_name"] == "Ada Lovelace" and summary["has_contact"]
    client.put("/api/profile/facts", json={"email": "mine@example.com"})
    copied = client.post("/api/skill/copy-contact").json()["copied"]
    assert "email" not in copied and {"first_name", "last_name", "phone", "city", "state", "linkedin"} <= set(copied)
    facts = client.get("/api/profile").json()["facts"]
    assert facts["email"] == "mine@example.com" and facts["city"] == "Austin"
    assert client.delete("/api/skill").json()["loaded"] is False


def test_letter_can_be_edited_and_editing_unlinks_the_word_file(monkeypatch):
    import json
    from api import claude_api
    from database import applications_database
    from tests.skill_sample import reply, skill_bytes
    client.post("/api/skill", files={"file": ("s.json", skill_bytes())})
    from config.settings import get_settings
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    get_settings.cache_clear()
    monkeypatch.setattr(claude_api, "ask_claude", lambda system, messages, **connection: claude_api.Reply(json.dumps(reply()), [], "m"))
    app_id = applications_database.create_application("https://example.com/j")["id"]
    client.put(f"/api/letters/{app_id}/posting", json={"posting_text": "Analyst wanted.", "letter_notes": ""})
    letter = client.post(f"/api/letters/{app_id}/write").json()
    assert letter["body_words"] == 9
    assert client.get(f"/api/letters/letter/{letter['id']}/word").status_code == 404
    assert client.post(f"/api/letters/letter/{letter['id']}/word").json()["document_id"]
    assert client.get(f"/api/letters/letter/{letter['id']}/word").status_code == 200
    edited = client.put(f"/api/letters/letter/{letter['id']}", json={"salutation": "Hello,", "paragraphs": ["New text.", " "], "closing": "Best,", "signature": "Ada"}).json()
    assert edited["result"]["letter"]["paragraphs"] == ["New text."] and edited["document_id"] is None
    assert client.get(f"/api/letters/{app_id}").json()["letter"]["result"]["letter"]["salutation"] == "Hello,"


def test_only_this_apps_own_extension_is_answered(monkeypatch):
    from config.settings import get_settings
    ours = {"origin": "chrome-extension://haiocnjhbfidfkjeebmjinccgpbhkfop"}
    assert client.get("/api/profile", headers=ours).status_code == 200
    assert client.get("/api/profile", headers={"origin": "chrome-extension://someotherextensionidxxxxxxxxxxxx"}).status_code == 403
    monkeypatch.setenv("GAJ_EXTENSION_IDS", "storeassignedidaaaaaaaaaaaaaaaaa")  # a store-published copy has its own id
    get_settings.cache_clear()
    assert client.get("/api/profile", headers={"origin": "chrome-extension://storeassignedidaaaaaaaaaaaaaaaaa"}).status_code == 200
    assert client.get("/api/profile", headers=ours).status_code == 200  # the development id keeps working
