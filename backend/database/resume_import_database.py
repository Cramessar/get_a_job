"""Atomically adds reviewed resume facts and entries, keeping existing user edits."""
import re
from hashlib import sha256

from database.connection_database import connect
from database.profile_database import LIST_COLUMNS


def import_profile(payload, known: set[str]) -> dict:
    added = {"facts": 0, "work_history": 0, "education": 0}
    updated = {"work_history": 0, "education": 0}
    with connect() as db:
        for key, value in payload.facts.items():
            if key in known and value.strip():
                added["facts"] += db.execute("INSERT OR IGNORE INTO facts (key, value) VALUES (?, ?)",
                                             (key, value.strip())).rowcount
        for table in ("work_history", "education"):
            columns = LIST_COLUMNS[table]
            identity = ("company", "title", "start_date") if table == "work_history" else ("school", "degree", "start_date", "end_date")
            existing = [dict(row) for row in db.execute(f"SELECT * FROM {table}")]
            for model in getattr(payload, table):
                entry = {key: value.strip() if isinstance(value, str) else int(value)
                         for key, value in model.model_dump(exclude={"source"}).items()}
                if not any(entry[key] for key in identity if not key.endswith("date")):
                    continue
                fingerprint = sha256(_identity(model.source).encode()).hexdigest() if model.source.strip() else ""
                imported = db.execute("SELECT entry_id FROM resume_import_sources WHERE fingerprint = ? AND table_name = ?",
                                      (fingerprint, table)).fetchone() if fingerprint else None
                match = next((row for row in existing if imported and row["id"] == imported["entry_id"]), None)
                match = match or next((row for row in existing if all(_identity(row[key]) == _identity(entry[key]) for key in identity)), None)
                if match:
                    new_id = match["id"]
                    # Booleans and dates describe a whole timeline; don't change existing job state.
                    fill = {key: entry[key] for key in columns if not match[key] and entry[key]
                            and key not in ("is_current", "start_date", "end_date")}
                    if fill:
                        db.execute(f"UPDATE {table} SET {', '.join(f'{key} = ?' for key in fill)} WHERE id = ?",
                                   [*fill.values(), match["id"]])
                        match.update(fill)
                        updated[table] += 1
                else:
                    new_id = db.execute(f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({', '.join('?' for _ in columns)})",
                                        [entry[key] for key in columns]).lastrowid
                    existing.append({**entry, "id": new_id})
                    added[table] += 1
                if fingerprint:
                    db.execute("INSERT INTO resume_import_sources (fingerprint, table_name, entry_id) VALUES (?, ?, ?) "
                               "ON CONFLICT(fingerprint, table_name) DO UPDATE SET entry_id = excluded.entry_id",
                               (fingerprint, table, new_id))
    return {"added": added, "updated": updated}


def _identity(value) -> str:
    return re.sub(r"\s+", " ", str(value)).strip().casefold()
