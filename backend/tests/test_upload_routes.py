from fastapi.testclient import TestClient

from database import documents_database
from jobs import fill_session_jobs, upload_jobs
from main import app

client = TestClient(app, base_url="http://127.0.0.1:8765")


def test_upload_routes_report_closed_sessions_and_validate_files():
    assert client.get("/api/fill/9999/upload").status_code == 409
    assert client.post("/api/fill/9999/upload/file", data={"request_id": "old"}, files={"file": ("empty.pdf", b"")}).status_code == 400


def test_upload_from_computer_passes_bytes_to_the_exact_request(monkeypatch):
    received = []

    async def attach(app_id, request_id, filename, content):
        received.append((app_id, request_id, filename, content))
        return {"filename": filename, "url": "https://example.com/apply"}

    monkeypatch.setattr(upload_jobs, "attach_computer", attach)
    response = client.post("/api/fill/42/upload/file", data={"request_id": "request-1"}, files={"file": ("sample.pdf", b"file bytes")})
    assert response.status_code == 200
    assert received == [(42, "request-1", "sample.pdf", b"file bytes")]
    assert documents_database.list_documents() == []


def test_saved_upload_cannot_take_a_letter_from_another_application(monkeypatch):
    from database import applications_database
    from types import SimpleNamespace
    other = applications_database.create_application("https://example.com/other")
    doc = documents_database.save_document("cover_letter", "other.pdf", b"sample", other["id"])
    monkeypatch.setattr(upload_jobs, "get_session", lambda _: SimpleNamespace())
    response = client.post("/api/fill/999/upload/saved", json={"request_id": "request-1", "document_id": doc["id"]})
    assert response.status_code == 404
