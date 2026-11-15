"""Endpoints for the AI assistant tab. A saved API key is never sent back to the website."""
from fastapi import APIRouter, HTTPException

from database import assistant_database
from jobs import assistant_jobs
from models.assistant_models import ConnectionIn

router = APIRouter(prefix="/api/assistant")


def _shown(connection: dict) -> dict:
    entry, key = connection["entry"], connection["api_key"]
    return {"kind": connection["kind"], "label": entry["label"], "about": entry["about"],
            "needs_key": entry["needs_key"], "takes_key": entry["needs_key"] or entry.get("key_optional", False),
            "key_page": entry.get("key_page", ""), "key_set": bool(key), "key_ending": key[-4:] if len(key) >= 12 else "",
            "model": connection["model"], "address": connection["address"],
            "address_editable": entry.get("address_editable", False), "is_command": "command" in entry,
            "installed": connection["installed"], "ready": connection["ready"], "in_use": connection["in_use"]}


def _summary() -> dict:
    shown = [_shown(connection) for connection in assistant_jobs.connections()]
    return {"connections": shown, "in_use": next((c for c in shown if c["in_use"]), None)}


def _known(kind: str) -> None:
    if kind not in assistant_jobs.kinds():
        raise HTTPException(404, "That kind of AI assistant is not known.")


@router.get("")
def read_assistant():
    return _summary()


@router.put("/{kind}")
def save_connection(kind: str, body: ConnectionIn):
    _known(kind)
    if body.address and not body.address.startswith(("http://", "https://")):
        raise HTTPException(400, "The server address must start with http:// or https://")
    assistant_database.save_connection(kind, body.model, body.address, body.api_key)
    return _summary()


@router.post("/{kind}/use")
def use_connection(kind: str):
    _known(kind)
    assistant_database.use_connection(kind)
    return _summary()


@router.post("/{kind}/test")
def test_connection(kind: str):
    _known(kind)
    return assistant_jobs.test(kind)
