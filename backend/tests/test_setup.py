from fastapi.testclient import TestClient

from database.connection_database import connect
from main import app

client = TestClient(app, base_url="http://127.0.0.1:8765")


def test_setup_resumes_and_skipped_steps_do_not_claim_completion():
    assert client.get("/api/setup").json() == {"current_step": "resume", "steps": {}}
    result = client.put("/api/setup", json={"current_step": "basics", "reviewed_step": "resume", "status": "skipped"})
    assert result.json() == {"current_step": "basics", "steps": {"resume": "skipped"}}
    client.put("/api/setup", json={"current_step": "experience", "reviewed_step": "basics"})
    # A new DB connection and client read the persisted state, not browser-local state.
    with connect() as db:
        assert db.execute("SELECT current_step FROM setup_state").fetchone()[0] == "experience"
    assert TestClient(app, base_url="http://127.0.0.1:8765").get("/api/setup").json()["steps"] == {"resume": "skipped", "basics": "reviewed"}
    assert client.put("/api/setup", json={"current_step": "invented"}).status_code == 422
