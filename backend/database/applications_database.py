"""Saves and reads the application tracker."""
import json

from database.connection_database import connect, now_text, rows

STATUSES = ("started", "submitted", "interviewing", "offer", "rejected", "withdrawn")
EDITABLE = ("company", "role", "status", "notes", "site", "resume_filename", "posting_text", "letter_notes")


def create_application(url: str) -> dict:
    with connect() as db:
        now = now_text()
        new_id = db.execute("INSERT INTO applications (url, created_at, updated_at) VALUES (?, ?, ?)",
                            (url, now, now)).lastrowid
    return get_application(new_id)


def get_application(application_id: int) -> dict | None:
    with connect() as db:
        row = db.execute("SELECT * FROM applications WHERE id = ?", (application_id,)).fetchone()
    return _with_report(dict(row)) if row else None


def list_applications() -> list[dict]:
    with connect() as db:
        found = rows(db.execute("SELECT * FROM applications ORDER BY created_at DESC, id DESC"))
    return [_with_report(row) for row in found]


def update_application(application_id: int, changes: dict) -> dict | None:
    changes = {key: value for key, value in changes.items() if key in EDITABLE and value is not None}
    if "status" in changes and changes["status"] not in STATUSES:
        raise ValueError(f"Unknown status: {changes['status']}")
    with connect() as db:
        for key, value in changes.items():
            db.execute(f"UPDATE applications SET {key} = ?, updated_at = ? WHERE id = ?",
                       (value, now_text(), application_id))
        if changes.get("status") == "submitted":
            db.execute("UPDATE applications SET submitted_at = ? WHERE id = ? AND submitted_at = ''",
                       (now_text(), application_id))
    return get_application(application_id)


def save_report(application_id: int, decisions: list[dict]) -> None:
    with connect() as db:
        db.execute("UPDATE applications SET report_json = ?, updated_at = ? WHERE id = ?",
                   (json.dumps(decisions), now_text(), application_id))


def delete_application(application_id: int) -> None:
    with connect() as db:
        db.execute("DELETE FROM applications WHERE id = ?", (application_id,))


def _with_report(row: dict) -> dict:
    row["report"] = json.loads(row.pop("report_json") or "[]")
    return row
