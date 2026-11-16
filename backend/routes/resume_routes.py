"""Upload -> local extraction -> editable review -> explicit, non-destructive profile import."""
from pathlib import Path

from fastapi import APIRouter, HTTPException, UploadFile

from database import documents_database, profile_database, resume_import_database
from jobs import resume_reading_jobs
from ingestion.resume_profile_ingest import parse_resume
from ingestion.resume_text_ingest import resume_text
from models.resume_models import ResumeImport
from matching.profile_catalog import catalog
from routes.documents_routes import LARGEST_FILE

router = APIRouter(prefix="/api/resume")


def preview(document_id: int) -> dict:
    document = documents_database.get_document(document_id)
    if not document or document["kind"] != "resume":
        raise HTTPException(404, "That résumé is no longer available.")
    supported = Path(document["path"]).suffix.lower() in (".pdf", ".docx", ".txt", ".md")
    result = parse_resume(resume_text(document["path"]) if supported else "")
    if not supported:
        result["warnings"] = ["This file is saved for attachments. To import its details, use PDF, DOCX, TXT, or Markdown."]
    result["existing_facts"] = profile_database.all_facts()
    return result


@router.post("/upload")
async def upload_resume(file: UploadFile):
    content = await file.read(LARGEST_FILE + 1)
    if not content or len(content) > LARGEST_FILE:
        raise HTTPException(400, "The file is empty or larger than 15 MB.")
    document = documents_database.save_document("resume", file.filename or "resume", content)
    return {"document": document, "preview": preview(document["id"])}


@router.post("/import")
def import_resume(payload: ResumeImport):
    return resume_import_database.import_profile(payload, {box.key for box in catalog() if not box.derived})


@router.post("/{document_id}/assistant")
def read_with_assistant(document_id: int):
    """Sends the résumé's text to the AI assistant in use. Nothing is saved; the result is for review."""
    try:
        result = resume_reading_jobs.read_with_assistant(document_id)
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    result["existing_facts"] = profile_database.all_facts()
    return result


@router.get("/{document_id}")
def read_preview(document_id: int):
    return preview(document_id)
