"""Opens the local database file and makes sure its tables exist."""
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone

from config.settings import get_settings
from database.schema_database import ADDED_COLUMNS, SCHEMA
from database.answer_migration import migrate_answers


def now_text() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


@contextmanager
def connect():
    settings = get_settings()
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(settings.database_path)
    connection.row_factory = sqlite3.Row
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(SCHEMA)
        for table, column, kind in ADDED_COLUMNS:
            if column not in {row["name"] for row in connection.execute(f"PRAGMA table_info({table})")}:
                connection.execute(f"ALTER TABLE {table} ADD COLUMN {column} {kind}")
        migrate_answers(connection)
        yield connection
        connection.commit()
    finally:
        connection.close()


def rows(cursor) -> list[dict]:
    return [dict(row) for row in cursor.fetchall()]
