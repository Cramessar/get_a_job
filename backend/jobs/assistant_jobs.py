"""Picks the AI assistant in use and passes questions to it. The connections themselves live in api/."""
import json
from functools import lru_cache
from pathlib import Path

from api import claude_api, command_api, openai_compatible_api
from config.settings import get_settings
from database import assistant_database
from models.assistant_models import AssistantUnavailable, Reply

KINDS_FILE = Path(__file__).parents[1] / "config" / "assistant_kinds.json"


@lru_cache
def kinds() -> dict[str, dict]:
    return {entry["kind"]: entry for entry in json.loads(KINDS_FILE.read_text(encoding="utf8"))["kinds"]}


def _connection(kind: str, saved: dict) -> dict:
    """One assistant's settings: what was saved, falling back to defaults and to the key in .env."""
    entry, row, settings = kinds()[kind], saved.get(kind, {}), get_settings()
    in_container = settings.browser_view_port is not None
    default_address = (entry.get("address_in_container") if in_container else None) or entry.get("address", "")
    key = row.get("api_key") or (settings.anthropic_api_key if kind == "anthropic" else "")
    model = row.get("model") or (settings.letter_model if kind == "anthropic" else entry.get("default_model", ""))
    address = (row.get("address") if entry.get("address_editable") else "") or default_address
    installed = command_api.is_installed(entry["command"]) if "command" in entry else True
    ready = installed and bool(key or not entry["needs_key"]) and bool(address or kind == "anthropic" or "command" in entry) \
        and bool(model or kind == "anthropic" or "command" in entry)
    return {"kind": kind, "entry": entry, "api_key": key, "model": model, "address": address,
            "installed": installed, "ready": ready, "in_use": bool(row.get("in_use"))}


def connections() -> list[dict]:
    saved = assistant_database.saved_connections()
    found = [_connection(kind, saved) for kind in kinds()]
    if not any(c["in_use"] for c in found):  # nothing chosen yet: a Claude key in .env keeps working as before
        found[0]["in_use"] = found[0]["ready"]
    return found


def in_use() -> dict | None:
    return next((c for c in connections() if c["in_use"]), None)


def ask(system: str, messages: list[dict]) -> Reply:
    """Sends one question to the assistant in use. Raises AssistantUnavailable with a plain reason."""
    connection = in_use()
    if connection is None:
        raise AssistantUnavailable("No AI assistant is set up yet. Choose one in the AI assistant tab.")
    return _ask(connection, system, messages)


def _ask(connection: dict, system: str, messages: list[dict]) -> Reply:
    kind, entry = connection["kind"], connection["entry"]
    if kind == "anthropic":
        return claude_api.ask_claude(system, messages, api_key=connection["api_key"], model=connection["model"])
    if "command" in entry:
        return command_api.ask_command(system, messages, command=entry["command"], model=connection["model"], label=entry["label"])
    return openai_compatible_api.ask_compatible(system, messages, address=connection["address"],
                                                api_key=connection["api_key"], model=connection["model"])


def test(kind: str) -> dict:
    """Tries the connection for real and lists the models it offers, so a model can be picked from a list."""
    connection = _connection(kind, assistant_database.saved_connections())
    entry = connection["entry"]
    try:
        if "command" in entry:
            reply = _ask(connection, "Reply with the single word: ready", [{"role": "user", "content": "Say ready."}])
            return {"ok": True, "message": f"{entry['label']} answered.", "models": [reply.model] if connection["model"] else []}
        if entry["needs_key"] and not connection["api_key"]:
            raise AssistantUnavailable("Add an API key first.")
        models = claude_api.list_models(connection["api_key"]) if kind == "anthropic" \
            else openai_compatible_api.list_models(connection["address"], connection["api_key"])
    except AssistantUnavailable as error:
        return {"ok": False, "message": str(error), "models": []}
    if not models:
        return {"ok": False, "message": "Connected, but the server offers no models. Download one first.", "models": []}
    return {"ok": True, "message": f"Connected. {len(models)} models available.", "models": models}
