"""Saves and reads the profile: single facts, work history and education."""
from database.connection_database import connect, rows

LIST_COLUMNS = {
    "work_history": ("company", "title", "location", "start_date", "end_date", "is_current", "description"),
    "education": ("school", "degree", "field_of_study", "start_date", "end_date", "grade"),
}


def all_facts() -> dict[str, str]:
    with connect() as db:
        return {row["key"]: row["value"] for row in db.execute("SELECT key, value FROM facts")}


def save_facts(facts: dict[str, str]) -> None:
    """A blank value removes the fact: missing stays missing, it is never stored as ''."""
    with connect() as db:
        for key, value in facts.items():
            value = (value or "").strip()
            if value:
                db.execute("INSERT INTO facts (key, value) VALUES (?, ?) "
                           "ON CONFLICT(key) DO UPDATE SET value = excluded.value", (key, value))
            else:
                db.execute("DELETE FROM facts WHERE key = ?", (key,))


def list_entries(table: str) -> list[dict]:
    _check(table)
    with connect() as db:
        return rows(db.execute(f"SELECT * FROM {table} ORDER BY start_date DESC, id DESC"))


def save_entry(table: str, values: dict, entry_id: int | None = None) -> int:
    columns = _check(table)
    data = [_clean(column, values.get(column)) for column in columns]
    with connect() as db:
        if entry_id is None:
            marks = ", ".join("?" for _ in columns)
            return db.execute(f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({marks})", data).lastrowid
        sets = ", ".join(f"{column} = ?" for column in columns)
        db.execute(f"UPDATE {table} SET {sets} WHERE id = ?", [*data, entry_id])
        return entry_id


def delete_entry(table: str, entry_id: int) -> None:
    _check(table)
    with connect() as db:
        db.execute(f"DELETE FROM {table} WHERE id = ?", (entry_id,))


def _check(table: str) -> tuple[str, ...]:
    if table not in LIST_COLUMNS:
        raise ValueError(f"Unknown profile list: {table}")
    return LIST_COLUMNS[table]


def _clean(column: str, value):
    if column == "is_current":
        return 1 if value else 0
    return str(value or "").strip()
