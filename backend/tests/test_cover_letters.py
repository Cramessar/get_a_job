import io
import json

import pytest
from docx import Document

from api import claude_api
from config.settings import get_settings
from database import applications_database, documents_database, letters_database, profile_database, skills_database
from ingestion.resume_text_ingest import resume_text
from jobs import cover_letter_jobs
from tests.skill_sample import reply, skill_bytes


class FakeClaude:
    """Stands in for the Claude API: hands back prepared replies and records what it was sent."""

    def __init__(self, monkeypatch, *replies):
        self.replies, self.calls = list(replies), []
        monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")  # makes Claude the assistant in use; the call itself is replaced
        get_settings.cache_clear()
        monkeypatch.setattr(claude_api, "ask_claude", self.ask)

    def ask(self, system, messages, **connection):
        self.calls.append({"system": system, "messages": json.loads(json.dumps(messages, default=str))})
        answer = self.replies.pop(0)
        text = answer if isinstance(answer, str) else json.dumps(answer)
        return claude_api.Reply(text=text, content=[{"type": "text", "text": text}], model="test-model")


def resume_file(text="Ada Lovelace\nAnalyst at Engines Ltd"):
    document = Document()
    for line in text.splitlines():
        document.add_paragraph(line)
    out = io.BytesIO()
    document.save(out)
    return documents_database.save_document("resume", "resume.docx", out.getvalue())


@pytest.fixture
def application():
    skills_database.save_skill(skill_bytes())
    created = applications_database.create_application("https://example.com/job")
    return applications_database.update_application(created["id"], {"posting_text": "Analyst wanted at Acme.", "letter_notes": "Keep it short."})


def test_skill_file_must_be_the_right_kind():
    with pytest.raises(ValueError):
        skills_database.save_skill(b"not json")
    with pytest.raises(ValueError):
        skills_database.save_skill(skill_bytes(format="something_else"))
    assert skills_database.read_skill() is None


def test_resume_words_are_read_from_a_word_file():
    saved = resume_file()
    path = documents_database.default_documents()["resume"]["path"]
    assert "Analyst at Engines Ltd" in resume_text(path) and saved["filename"] == "resume.docx"
    assert resume_text("picture.png") == ""


def test_letter_is_written_checked_and_saved(application, monkeypatch):
    resume_file()
    fake = FakeClaude(monkeypatch, "```json\n" + json.dumps(reply()) + "\n```")
    saved = cover_letter_jobs.write_letter(application["id"])
    assert saved["status"] == "draft" and saved["result"]["letter"]["salutation"] == "Dear Acme Hiring Team,"
    sent = json.dumps(fake.calls[0]["messages"])
    assert "Analyst wanted at Acme." in sent and "Keep it short." in sent and "engines_01" in sent
    assert "Analyst at Engines Ltd" in sent and "Invent nothing." in fake.calls[0]["system"]
    assert letters_database.latest_letter(application["id"])["id"] == saved["id"]


def test_a_reply_citing_unknown_evidence_is_sent_back_once_then_refused(application, monkeypatch):
    fake = FakeClaude(monkeypatch, reply(source_id="made_up_source"), reply())
    assert cover_letter_jobs.write_letter(application["id"])["status"] == "draft"
    assert "made_up_source" in json.dumps(fake.calls[1]["messages"][-1])
    FakeClaude(monkeypatch, "not json at all", {"status": "draft"})
    with pytest.raises(cover_letter_jobs.LetterProblem, match="failed the skill's checks"):
        cover_letter_jobs.write_letter(application["id"])


def test_a_different_person_never_gets_the_skill_owners_history(application, monkeypatch):
    profile_database.save_facts({"first_name": "Grace", "last_name": "Hopper", "email": "grace@example.com"})
    with pytest.raises(cover_letter_jobs.LetterProblem, match="résumé"):
        cover_letter_jobs.write_letter(application["id"])  # no résumé yet, and Ada's profile must not be used
    resume_file("Grace Hopper\nCompiler engineer")
    fake = FakeClaude(monkeypatch, reply(source_id="request.candidate_override.background_text", name="Grace Hopper"))
    cover_letter_jobs.write_letter(application["id"])
    sent = json.dumps(fake.calls[0]["messages"])
    assert "Compiler engineer" in sent and "Grace Hopper" in sent
    for private in ("Engines Ltd", "ada@example.com", "ADA-ONLY-EXAMPLE", "512-555-0100"):
        assert private not in sent


def test_word_file_belongs_to_its_application_and_wins_over_the_general_letter(application, monkeypatch):
    general = documents_database.save_document("cover_letter", "general.docx", b"x")
    FakeClaude(monkeypatch, reply())
    saved = cover_letter_jobs.save_as_word(cover_letter_jobs.write_letter(application["id"])["id"])
    mine = documents_database.default_documents(application["id"])["cover_letter"]
    assert mine["filename"] == "Ada Lovelace Cover Letter - Acme.docx" and mine["id"] == saved["document_id"]
    assert documents_database.default_documents()["cover_letter"]["id"] == general["id"]
    assert [d["filename"] for d in documents_database.list_documents()] == ["general.docx"]
    text = "\n".join(p.text for p in Document(mine["path"]).paragraphs)
    assert text.startswith("Ada Lovelace\nAustin, TX | ada@example.com\nNovember 15, 2026\nDear Acme Hiring Team,")
    assert text.endswith("Sincerely,\nAda Lovelace") and "SQL" not in text  # fit notes stay out of the letter


def test_missing_pieces_are_reported_plainly(monkeypatch):
    created = applications_database.create_application("https://example.com/job")
    with pytest.raises(cover_letter_jobs.LetterProblem, match="No writing skill"):
        cover_letter_jobs.write_letter(created["id"])
    skills_database.save_skill(skill_bytes())
    with pytest.raises(cover_letter_jobs.LetterProblem, match="no job posting"):
        cover_letter_jobs.write_letter(created["id"])
    applications_database.update_application(created["id"], {"posting_text": "A job."})
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with pytest.raises(cover_letter_jobs.LetterProblem, match="No AI assistant is set up"):
        cover_letter_jobs.write_letter(created["id"])
