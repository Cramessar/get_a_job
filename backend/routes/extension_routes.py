"""Endpoints for the browser extension. Only the app's own extension can reach them (see local_only.py)."""
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from jobs import assistant_jobs, extension_ai_jobs, extension_jobs
from matching.learning_rules import RULES
from models.extension_models import AnswerRequest, DraftRequest, LearnRequest, OutcomesRequest, PlanRequest, ScanRequest

router = APIRouter(prefix="/api/extension")


def _known(action, *args):
    try:
        return action(*args)
    except KeyError as error:
        raise HTTPException(404, str(error.args[0])) from error
    except ValueError as error:  # a plain reason, such as no assistant set up, or a question only the owner can answer
        raise HTTPException(400, str(error)) from error


@router.get("/hello")
def hello():
    """Tells the extension it found the app, and which fields it must never read."""
    assistant = assistant_jobs.in_use()
    shown = {"label": assistant["entry"]["label"], "kind": assistant["kind"], "model": assistant["model"]} if assistant else None
    return {"app": "get-a-job", "private_fields": RULES["private_fields"], "assistant": shown}


@router.post("/plan")
def plan_page(body: PlanRequest):
    if not body.url.startswith(("http://", "https://")):
        raise HTTPException(400, "The app only fills web pages.")
    return extension_jobs.plan_page(body)


@router.post("/outcomes")
def record_outcomes(body: OutcomesRequest):
    return _known(extension_jobs.record_outcomes, body)


@router.post("/learn")
def learn(body: LearnRequest):
    return _known(extension_jobs.learn, body)


@router.get("/documents/{document_id}")
def document(document_id: int):
    path, filename = _known(extension_jobs.document_path, document_id)
    return FileResponse(path, filename=filename)


@router.post("/suggest")
def suggest(body: ScanRequest):
    """Asks the AI assistant for answers to the blank fields. Nothing is typed into the page."""
    return _known(extension_ai_jobs.suggest, body)


@router.post("/draft")
def draft(body: DraftRequest):
    """A draft for one written question, to edit before using. Nothing is typed into the page."""
    return _known(extension_ai_jobs.draft, body)


@router.post("/answer")
def answer(body: AnswerRequest):
    """Steps that put the owner's own answers (typed, or accepted suggestions) into the page."""
    return _known(extension_ai_jobs.answer, body)
