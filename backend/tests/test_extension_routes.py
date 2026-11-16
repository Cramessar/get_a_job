"""The endpoints the browser extension uses. The extension itself is tested in extension/tests."""
from fastapi.testclient import TestClient

from config.settings import DEVELOPMENT_EXTENSION_ID
from database import answers_database, documents_database, profile_database
from main import app

client = TestClient(app, base_url="http://127.0.0.1:8765", headers={"origin": f"chrome-extension://{DEVELOPMENT_EXTENSION_ID}"})


def field(field_id, label, kind="text", **more):
    return {"field_id": field_id, "kind": kind, "label": label, "frame_id": 0, **more}


def plan(fields, url="https://jobs.lever.co/acme/1/apply", **more):
    return client.post("/api/extension/plan", json={"url": url, "title": "Acme - Analyst", "fields": fields, **more}).json()


def test_hello_names_the_app_and_the_private_fields():
    hello = client.get("/api/extension/hello").json()
    assert hello["app"] == "get-a-job" and "password" in hello["private_fields"]


def test_a_page_is_planned_with_steps_for_each_kind_of_field():
    profile_database.save_facts({"first_name": "Ada", "last_name": "Lovelace", "city": "Austin", "state": "TX",
                                 "country": "United States", "work_authorized": "Yes"})
    resume = documents_database.save_document("resume", "ada.pdf", b"%PDF")
    options = [{"option_id": "a1", "label": "Yes"}, {"option_id": "a2", "label": "No"}]
    result = plan([
        field("f1", "Full name", html_name="name"),
        field("f2", "Current location", html_name="location"),
        field("f3", "Are you legally authorized to work here?", "radio", options=options),
        field("f4", "Country", "select", options=[{"option_id": "0", "label": "Choose"}, {"option_id": "1", "label": "United States of America"}]),
        field("f5", "Country of residence", "combobox"),
        field("f6", "Resume/CV", "file", html_name="resume"),
        field("f7", "Phone", html_name="phone"),
        field("f8", "Email", current_value="already@example.com"),
    ])
    steps = {step["field_id"]: step for step in result["steps"]}
    assert steps["f1"]["value"] == "Ada Lovelace"
    assert steps["f2"]["hint"] == {"pick_suggestion": ".dropdown-results > *"}  # Lever's location list
    assert steps["f3"]["option_ids"] == ["a1"] and steps["f4"]["option_index"] == 1
    assert "united states of america" in steps["f5"]["wordings"]
    assert steps["f6"]["document"] == {"id": resume["id"], "filename": "ada.pdf"}
    assert set(steps) == {"f1", "f2", "f3", "f4", "f5", "f6"}  # nothing saved for phone; email already had a value
    application = result["application"]
    assert (application["site"], application["company"], application["role"]) == ("Lever", "Acme", "Analyst")
    assert application["resume_filename"] == "ada.pdf"
    statuses = {row["field_id"]: row["status"] for row in application["report"]}
    assert statuses["f7"] == "blank" and statuses["f8"] == "kept" and statuses["f1"] == "filled"


def test_the_same_tab_keeps_its_application_until_it_leaves_the_site():
    first = plan([field("a", "Email")])["application"]
    again = plan([field("a", "Email")], url="https://jobs.lever.co/acme/1/apply/step-2", application_id=first["id"])
    assert again["application"]["id"] == first["id"]
    elsewhere = plan([field("a", "Email")], url="https://boards.greenhouse.io/other/jobs/2", application_id=first["id"])
    assert elsewhere["application"]["id"] != first["id"]
    assert client.post("/api/extension/plan", json={"url": "file:///etc/passwd", "fields": []}).status_code == 400


def test_a_value_the_page_refused_is_flagged():
    profile_database.save_facts({"email": "ada@example.com"})
    application = plan([field("e", "Email")])["application"]
    after = client.post("/api/extension/outcomes", json={"application_id": application["id"],
                        "outcomes": [{"field_id": "e", "worked": False, "note": "The page did not take the text."}]}).json()
    assert after["report"][0]["status"] == "check" and after["report"][0]["note"] == "The page did not take the text."


def test_what_the_owner_typed_is_learned_only_for_fields_left_to_them():
    profile_database.save_facts({"email": "ada@example.com"})
    application = plan([field("e", "Email"), field("q", "Favourite spreadsheet function")])["application"]
    typed = [field("e", "Email", current_value="changed@example.com"), field("q", "Favourite spreadsheet function", current_value="XLOOKUP")]
    learned = client.post("/api/extension/learn", json={"application_id": application["id"], "url": "https://jobs.lever.co/acme/1/apply",
                                                         "fields": typed}).json()
    assert learned["learned"] == 1  # the email was filled by the app, so changing it on the page is not learned here
    assert answers_database.list_answers()[0]["answer"] == "XLOOKUP" and profile_database.all_facts()["email"] == "ada@example.com"
    assert client.post("/api/extension/learn", json={"application_id": 999, "url": "https://x.example", "fields": []}).status_code == 404


def test_a_saved_document_can_be_fetched_for_an_upload_box():
    saved = documents_database.save_document("resume", "ada.pdf", b"%PDF-1.4 sample")
    response = client.get(f"/api/extension/documents/{saved['id']}")
    assert response.status_code == 200 and response.content == b"%PDF-1.4 sample"
    assert client.get("/api/extension/documents/999").status_code == 404
