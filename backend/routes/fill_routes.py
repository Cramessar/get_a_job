"""Endpoints for the Fill tab: open an application, fill the page, answer or learn fields."""
import asyncio

from fastapi import APIRouter, Form, HTTPException, UploadFile
from pydantic import BaseModel, Field

from api.browser_api import BrowserUnavailable
from database import applications_database
from jobs import answer_draft_jobs, fill_page_jobs, fill_proposal_jobs, fill_session_jobs, upload_jobs
from models.vault_models import FieldAnswer, OpenRequest
from routes.documents_routes import LARGEST_FILE

router = APIRouter(prefix="/api/fill")


class SavedUpload(BaseModel):
    request_id: str = Field(min_length=1, max_length=64)
    document_id: int


class CancelUpload(BaseModel):
    request_id: str = Field(min_length=1, max_length=64)


async def _run(action):
    try:
        return await action
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    except KeyError as error:
        raise HTTPException(404, str(error.args[0])) from error
    except fill_session_jobs.SessionGone as error:
        raise HTTPException(409, str(error)) from error
    except BrowserUnavailable as error:
        raise HTTPException(503, str(error)) from error


@router.get("/open")
def open_sessions():
    return fill_session_jobs.open_application_ids()


@router.post("/open")
async def open_application(body: OpenRequest):
    return await _run(fill_session_jobs.open_application(body.url))


@router.post("/{application_id}/reopen")
async def reopen_application(application_id: int):
    saved = applications_database.get_application(application_id)
    if saved is None:
        raise HTTPException(404, "That application is not in the tracker.")
    return await _run(fill_session_jobs.open_application(saved["url"], application_id))


@router.post("/{application_id}/fill")
async def fill_page(application_id: int):
    return await _run(fill_page_jobs.fill_page(application_id))


@router.post("/{application_id}/answer")
async def answer_field(application_id: int, body: FieldAnswer):
    return await _run(fill_page_jobs.answer_field(application_id, body.field_id, body.answer, body.save))


@router.post("/{application_id}/learn")
async def learn_from_page(application_id: int):
    return await _run(fill_page_jobs.learn_from_page(application_id))


@router.get("/{application_id}/upload")
async def pending_upload(application_id: int):
    return await _run(upload_jobs.pending_upload(application_id))


@router.post("/{application_id}/upload/saved")
async def attach_saved(application_id: int, body: SavedUpload):
    return await _run(upload_jobs.attach_saved(application_id, body.request_id, body.document_id))


@router.post("/{application_id}/upload/file")
async def attach_computer(application_id: int, file: UploadFile, request_id: str = Form(...)):
    content = await file.read(LARGEST_FILE + 1)
    if not content or len(content) > LARGEST_FILE:
        raise HTTPException(400, "The file is empty or larger than 15 MB.")
    return await _run(upload_jobs.attach_computer(application_id, request_id, file.filename or "document", content))


@router.post("/{application_id}/upload/cancel")
async def cancel_upload(application_id: int, body: CancelUpload):
    return await _run(upload_jobs.cancel_upload(application_id, body.request_id))


class DraftRequest(BaseModel):
    field_id: str = Field(min_length=1, max_length=64)


@router.post("/{application_id}/draft")
async def draft_answer(application_id: int, body: DraftRequest):
    """Asks the AI assistant for a draft. Nothing is typed into the page or saved by this call."""
    return await _run(asyncio.to_thread(answer_draft_jobs.draft_answer, application_id, body.field_id))


class AcceptRequest(BaseModel):
    field_ids: list[str] | None = Field(default=None, max_length=200)  # None accepts all that need no second look


@router.post("/{application_id}/propose")
async def propose_answers(application_id: int):
    """Asks the AI assistant to propose answers for the blank fields. Nothing is typed into the page."""
    return await _run(fill_proposal_jobs.propose(application_id))


@router.post("/{application_id}/accept")
async def accept_proposals(application_id: int, body: AcceptRequest):
    return await _run(fill_proposal_jobs.accept(application_id, body.field_ids))


class LearningUpdate(BaseModel):
    enabled: bool


@router.get("/{application_id}/learning")
def learning_status(application_id: int):
    try:
        return fill_session_jobs.get_session(application_id).learning.status()
    except fill_session_jobs.SessionGone as error:
        raise HTTPException(409, str(error)) from error


@router.put("/{application_id}/learning")
async def update_learning(application_id: int, body: LearningUpdate):
    async def change():
        return await fill_session_jobs.get_session(application_id).learning.set_enabled(body.enabled)
    return await _run(change())
