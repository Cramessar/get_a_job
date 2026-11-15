"""Endpoints for the Cover letters tab: the posting, writing, editing and the Word file."""
import asyncio

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from database import applications_database, documents_database, letters_database
from jobs import cover_letter_jobs, fill_session_jobs
from letters.letter_checks import body_words
from models.vault_models import LetterEdit, PostingIn

router = APIRouter(prefix="/api/letters")


def _shown(letter: dict | None) -> dict | None:
    if letter and letter["result"].get("letter"):
        letter["body_words"] = body_words(letter["result"]["letter"])
    return letter


def _fail(error: Exception):
    status = 409 if isinstance(error, fill_session_jobs.SessionGone) else 400
    raise HTTPException(status, str(error)) from error


@router.get("/{application_id}")
def read_letter(application_id: int):
    application = applications_database.get_application(application_id)
    if application is None:
        raise HTTPException(404, "That application is not in the tracker.")
    return {"application": application, "letter": _shown(letters_database.latest_letter(application_id)),
            "tab_open": application_id in fill_session_jobs.open_application_ids()}


@router.put("/{application_id}/posting")
def save_posting(application_id: int, body: PostingIn):
    return applications_database.update_application(application_id, body.model_dump())


@router.post("/{application_id}/read-posting")
async def read_posting(application_id: int):
    try:
        return await cover_letter_jobs.read_posting(application_id)
    except (cover_letter_jobs.LetterProblem, fill_session_jobs.SessionGone) as error:
        _fail(error)


@router.post("/{application_id}/write")
async def write_letter(application_id: int):
    try:  # the model call takes a while, so it runs off the main loop
        return _shown(await asyncio.to_thread(cover_letter_jobs.write_letter, application_id))
    except cover_letter_jobs.LetterProblem as error:
        _fail(error)


@router.put("/letter/{letter_id}")
def edit_letter(letter_id: int, body: LetterEdit):
    saved = letters_database.get_letter(letter_id)
    paragraphs = [paragraph.strip() for paragraph in body.paragraphs if paragraph.strip()]
    if saved is None or saved["result"].get("letter") is None or not paragraphs:
        raise HTTPException(400, "There is no letter to change, or the new text is empty.")
    saved["result"]["letter"].update({**body.model_dump(), "paragraphs": paragraphs})
    return _shown(letters_database.update_letter(letter_id, result=saved["result"]))


@router.post("/letter/{letter_id}/word")
def save_as_word(letter_id: int):
    try:
        return _shown(cover_letter_jobs.save_as_word(letter_id))
    except cover_letter_jobs.LetterProblem as error:
        _fail(error)


@router.get("/letter/{letter_id}/word")
def download_word(letter_id: int):
    saved = letters_database.get_letter(letter_id)
    document = documents_database.get_document(saved["document_id"]) if saved and saved["document_id"] else None
    if document is None:
        raise HTTPException(404, "This letter has not been saved as a Word file yet.")
    return FileResponse(document["path"], filename=document["filename"])
