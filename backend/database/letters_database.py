"""Saves and reads the cover letters written for each application."""
import json

from database.connection_database import connect, now_text


def save_letter(application_id: int, result: dict, model: str) -> dict:
    with connect() as db:
        now = now_text()
        new_id = db.execute(
            "INSERT INTO cover_letters (application_id, status, result_json, model, created_at, updated_at) "
            "VALUES (?, ?, ?, ?, ?, ?)", (application_id, result["status"], json.dumps(result), model, now, now),
        ).lastrowid
    return get_letter(new_id)


def get_letter(letter_id: int) -> dict | None:
    with connect() as db:
        row = db.execute("SELECT * FROM cover_letters WHERE id = ?", (letter_id,)).fetchone()
    return _open(row)


def latest_letter(application_id: int) -> dict | None:
    with connect() as db:
        row = db.execute("SELECT * FROM cover_letters WHERE application_id = ? ORDER BY id DESC LIMIT 1",
                         (application_id,)).fetchone()
    return _open(row)


def update_letter(letter_id: int, result: dict | None = None, document_id: int | None = None) -> dict | None:
    with connect() as db:
        if result is not None:  # an edited letter no longer matches its saved Word file
            db.execute("UPDATE cover_letters SET result_json = ?, document_id = NULL, updated_at = ? WHERE id = ?",
                       (json.dumps(result), now_text(), letter_id))
        if document_id is not None:
            db.execute("UPDATE cover_letters SET document_id = ? WHERE id = ?", (document_id, letter_id))
    return get_letter(letter_id)


def _open(row) -> dict | None:
    if row is None:
        return None
    letter = dict(row)
    letter["result"] = json.loads(letter.pop("result_json"))
    return letter
