import pytest

from database import answers_database, applications_database, documents_database, profile_database


def test_blank_fact_is_removed_not_stored_as_empty():
    profile_database.save_facts({"email": "a@example.com", "phone": "555"})
    profile_database.save_facts({"phone": "  "})
    assert profile_database.all_facts() == {"email": "a@example.com"}


def test_work_history_newest_first_and_editable():
    old = profile_database.save_entry("work_history", {"company": "Old Co", "start_date": "2019-01"})
    profile_database.save_entry("work_history", {"company": "New Co", "start_date": "2023-05", "is_current": True})
    profile_database.save_entry("work_history", {"company": "Older Co", "start_date": "2019-01"}, old)
    assert [e["company"] for e in profile_database.list_entries("work_history")] == ["New Co", "Older Co"]
    profile_database.delete_entry("work_history", old)
    assert len(profile_database.list_entries("work_history")) == 1


def test_unknown_profile_list_is_refused():
    with pytest.raises(ValueError):
        profile_database.list_entries("facts; DROP TABLE facts")


def test_same_question_wording_replaces_the_saved_answer():
    answers_database.save_answer("Why us?", "First")
    answers_database.save_answer("why us", "Second")
    saved = answers_database.list_answers()
    assert len(saved) == 1 and saved[0]["answer"] == "Second"


def test_first_document_of_a_kind_becomes_the_default_and_delete_passes_it_on():
    first = documents_database.save_document("resume", "one.pdf", b"1")
    second = documents_database.save_document("resume", "../two.pdf", b"2")
    assert second["filename"] == "two.pdf"
    stored = documents_database.default_documents()["resume"]["path"]
    assert stored.endswith("one.pdf") and "/one.pdf" in stored.replace("\\", "/")  # uploaded under its own name
    assert documents_database.default_documents()["resume"]["id"] == first["id"]
    documents_database.delete_document(first["id"])
    assert documents_database.default_documents()["resume"]["id"] == second["id"]
    assert "cover_letter" not in documents_database.default_documents()


def test_application_submitted_date_is_set_once():
    created = applications_database.create_application("https://example.com/job")
    assert created["status"] == "started" and created["submitted_at"] == ""
    done = applications_database.update_application(created["id"], {"status": "submitted", "company": "Acme"})
    assert done["submitted_at"] and done["company"] == "Acme"
    with pytest.raises(ValueError):
        applications_database.update_application(created["id"], {"status": "won"})
