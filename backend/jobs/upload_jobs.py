"""Transfers only the document the user explicitly selected to the active browser chooser."""
import mimetypes
import re
from pathlib import Path

from database import applications_database, documents_database
from jobs.fill_session_jobs import get_session


async def pending_upload(application_id: int):
    session = get_session(application_id)
    return await session.upload.status(session.page)


async def attach_saved(application_id: int, request_id: str, document_id: int):
    session = get_session(application_id)
    document = documents_database.get_document(document_id)
    if not document or document.get("application_id") not in (None, application_id):
        raise KeyError("That saved file is not available for this application.")
    if not Path(document["path"]).is_file():
        raise ValueError("The saved file is missing. Choose it from your computer again.")
    target = await session.upload.attach(session.page, request_id, document["path"])
    if document["kind"] == "resume":
        applications_database.update_application(application_id, {"resume_filename": document["filename"]})
    return {"filename": document["filename"], "url": target["url"]}


async def attach_computer(application_id: int, request_id: str, filename: str, content: bytes):
    session = get_session(application_id)
    filename = re.sub(r"[^\w.\- ]", "_", Path(filename).name) or "document"
    target = await session.upload.attach(session.page, request_id, {
        "name": filename, "mimeType": mimetypes.guess_type(filename)[0] or "application/octet-stream", "buffer": content,
    })
    return {"filename": filename, "url": target["url"]}


async def cancel_upload(application_id: int, request_id: str):
    get_session(application_id).upload.cancel(request_id)
    return {"cancelled": True}
