"""Keeps résumé and cover letter files: the file on disk plus one row describing it."""
import re
import uuid
from pathlib import Path

from config.settings import get_settings
from database.connection_database import connect, now_text, rows

KINDS = ("resume", "cover_letter")


def list_documents() -> list[dict]:
    with connect() as db:
        return rows(db.execute("SELECT * FROM documents ORDER BY kind, uploaded_at DESC"))


def save_document(kind: str, filename: str, content: bytes) -> dict:
    if kind not in KINDS:
        raise ValueError(f"Unknown document kind: {kind}")
    safe_name = re.sub(r"[^\w.\- ]", "_", Path(filename).name) or "document"
    # Each file gets its own folder so the employer sees the original filename on upload.
    stored_name = f"{uuid.uuid4().hex[:8]}/{safe_name}"
    target = get_settings().documents_dir / stored_name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(content)
    with connect() as db:
        first_of_kind = db.execute("SELECT COUNT(*) FROM documents WHERE kind = ?", (kind,)).fetchone()[0] == 0
        new_id = db.execute(
            "INSERT INTO documents (kind, filename, stored_name, is_default, uploaded_at) VALUES (?, ?, ?, ?, ?)",
            (kind, safe_name, stored_name, 1 if first_of_kind else 0, now_text()),
        ).lastrowid
        return dict(db.execute("SELECT * FROM documents WHERE id = ?", (new_id,)).fetchone())


def set_default(document_id: int) -> None:
    with connect() as db:
        row = db.execute("SELECT kind FROM documents WHERE id = ?", (document_id,)).fetchone()
        if row:
            db.execute("UPDATE documents SET is_default = (id = ?) WHERE kind = ?", (document_id, row["kind"]))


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
            db.execute("UPDATE documents SET is_default = 1 WHERE id = (SELECT id FROM documents "
                       "WHERE kind = ? ORDER BY uploaded_at DESC LIMIT 1)", (row["kind"],))


def default_documents() -> dict[str, dict]:
    """The file to attach for each kind, with its full path. A kind with no file is absent."""
    folder = get_settings().documents_dir
    found = {}
    for document in list_documents():
        if document["is_default"]:
            found[document["kind"]] = {**document, "path": str(folder / document["stored_name"])}
    return found
