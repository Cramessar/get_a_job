"""The app hands out its own browser extension, and the extension can mark an application submitted."""
import io
import zipfile

from fastapi.testclient import TestClient

from config.settings import DEVELOPMENT_EXTENSION_ID
from database import applications_database
from main import app

page = TestClient(app, base_url="http://127.0.0.1:8765")
extension = TestClient(app, base_url="http://127.0.0.1:8765", headers={"origin": f"chrome-extension://{DEVELOPMENT_EXTENSION_ID}"})


def test_the_extension_downloads_as_a_ready_to_load_folder():
    response = page.get("/api/extension/download")
    assert response.status_code == 200 and "get-a-job-extension.zip" in response.headers["content-disposition"]
    names = zipfile.ZipFile(io.BytesIO(response.content)).namelist()
    assert "get-a-job-extension/manifest.json" in names and "get-a-job-extension/worker/background.js" in names
    assert not any("/tests/" in name or name.endswith(".py") for name in names)  # only what the browser loads


def test_the_extension_can_mark_an_application_submitted():
    created = applications_database.create_application("https://example.com/apply")
    marked = extension.post("/api/extension/submitted", json={"application_id": created["id"]}).json()
    assert marked["status"] == "submitted" and marked["submitted_at"]
    assert extension.post("/api/extension/submitted", json={"application_id": 999}).status_code == 404


def test_the_browser_step_is_part_of_getting_started():
    assert page.put("/api/setup", json={"current_step": "browser", "reviewed_step": "browser"}).json()["steps"] == {"browser": "reviewed"}
