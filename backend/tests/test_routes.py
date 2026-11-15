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
