"""Saved AI assistant connections: one row per kind, plus which one is in use.
API keys are stored here, in the local data folder, and are never handed back to the website."""
from database.connection_database import connect, now_text, rows

def saved_connections() -> dict[str, dict]:
    with connect() as db:
        return {row["kind"]: row for row in rows(db.execute("SELECT * FROM assistant_connections"))}


def save_connection(kind: str, model: str, address: str, api_key: str | None) -> None:
    with connect() as db:
        db.execute("INSERT INTO assistant_connections (kind, model, address, updated_at) VALUES (?, ?, ?, ?) "
                   "ON CONFLICT(kind) DO UPDATE SET model = excluded.model, address = excluded.address, "
                   "updated_at = excluded.updated_at", (kind, model.strip(), address.strip(), now_text()))
        if api_key is not None:
            db.execute("UPDATE assistant_connections SET api_key = ? WHERE kind = ?", (api_key.strip(), kind))


def use_connection(kind: str) -> None:
    with connect() as db:
        db.execute("INSERT OR IGNORE INTO assistant_connections (kind, updated_at) VALUES (?, ?)", (kind, now_text()))
        db.execute("UPDATE assistant_connections SET in_use = (kind = ?)", (kind,))
