"""Keeps résumé and cover letter files: the file on disk plus one row describing it."""
import re
import uuid
from pathlib import Path

from config.settings import get_settings
from database.connection_database import connect, now_text, rows

KINDS = ("resume", "cover_letter")


def list_documents() -> list[dict]:
    """The general files. Letters written for one application are listed with that application."""
    with connect() as db:
        return rows(db.execute("SELECT * FROM documents WHERE application_id IS NULL ORDER BY kind, uploaded_at DESC"))


def save_document(kind: str, filename: str, content: bytes, application_id: int | None = None) -> dict:
    """With application_id, the file belongs to that one application and replaces its earlier one."""
    if kind not in KINDS:
        raise ValueError(f"Unknown document kind: {kind}")
    safe_name = re.sub(r"[^\w.\- ]", "_", Path(filename).name) or "document"
    # Each file gets its own folder so the employer sees the original filename on upload.
    stored_name = f"{uuid.uuid4().hex[:8]}/{safe_name}"
    target = get_settings().documents_dir / stored_name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(content)
    if application_id is not None:
        for old in _for_application(application_id, kind):
            delete_document(old["id"])
    with connect() as db:
        first_of_kind = application_id is None and db.execute(
            "SELECT COUNT(*) FROM documents WHERE kind = ? AND application_id IS NULL", (kind,)).fetchone()[0] == 0
        new_id = db.execute(
            "INSERT INTO documents (kind, filename, stored_name, is_default, uploaded_at, application_id) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (kind, safe_name, stored_name, 1 if first_of_kind else 0, now_text(), application_id),
        ).lastrowid
        return dict(db.execute("SELECT * FROM documents WHERE id = ?", (new_id,)).fetchone())


def get_document(document_id: int) -> dict | None:
    with connect() as db:
        row = db.execute("SELECT * FROM documents WHERE id = ?", (document_id,)).fetchone()
    return {**dict(row), "path": str(get_settings().documents_dir / row["stored_name"])} if row else None


def _for_application(application_id: int, kind: str) -> list[dict]:
    with connect() as db:
        return rows(db.execute("SELECT * FROM documents WHERE application_id = ? AND kind = ?", (application_id, kind)))


def set_default(document_id: int) -> None:
    with connect() as db:
        row = db.execute("SELECT kind FROM documents WHERE id = ?", (document_id,)).fetchone()
        if row:
            db.execute("UPDATE documents SET is_default = (id = ?) WHERE kind = ? AND application_id IS NULL",
                       (document_id, row["kind"]))


def delete_document(document_id: int) -> None:
    with connect() as db:
        row = db.execute("SELECT * FROM documents WHERE id = ?", (document_id,)).fetchone()
        if not row:
            return
        db.execute("DELETE FROM documents WHERE id = ?", (document_id,))
        stored = get_settings().documents_dir / row["stored_name"]
        stored.unlink(missing_ok=True)
        if stored.parent != get_settings().documents_dir and stored.parent.exists():
            stored.parent.rmdir()
        if row["is_default"]:
            db.execute("UPDATE documents SET is_default = 1 WHERE id = (SELECT id FROM documents WHERE kind = ? "
                       "AND application_id IS NULL ORDER BY uploaded_at DESC LIMIT 1)", (row["kind"],))


def default_documents(application_id: int | None = None) -> dict[str, dict]:
    """The file to attach for each kind, with its full path. A kind with no file is absent.
    A file written for this application (its cover letter) wins over the general one."""
    folder = get_settings().documents_dir
    found = {}
    for document in list_documents():
        if document["is_default"]:
            found[document["kind"]] = {**document, "path": str(folder / document["stored_name"])}
    if application_id is not None:
        for kind in KINDS:
            for document in _for_application(application_id, kind):
                found[kind] = {**document, "path": str(folder / document["stored_name"])}
    return found
