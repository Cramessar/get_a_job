"""Endpoints for the browser extension. Only the app's own extension can reach them (see local_only.py)."""
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from jobs import extension_jobs
from matching.learning_rules import RULES
from models.extension_models import LearnRequest, OutcomesRequest, PlanRequest

router = APIRouter(prefix="/api/extension")


def _known(action, *args):
    try:
        return action(*args)
    except KeyError as error:
        raise HTTPException(404, str(error.args[0])) from error


@router.get("/hello")
def hello():
    """Tells the extension it found the app, and which fields it must never read."""
    return {"app": "get-a-job", "private_fields": RULES["private_fields"]}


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
