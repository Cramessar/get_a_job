"""Stores getting-started progress alongside the profile, so it survives app restarts."""
import json

from database.connection_database import connect


def read_setup() -> dict:
    with connect() as db:
        row = db.execute("SELECT * FROM setup_state WHERE id = 1").fetchone()
    return {"current_step": row["current_step"], "steps": json.loads(row["steps"])} if row else {"current_step": "resume", "steps": {}}


def save_setup(update) -> dict:
    with connect() as db:
        row = db.execute("SELECT * FROM setup_state WHERE id = 1").fetchone()
        steps = json.loads(row["steps"]) if row else {}
        current = update.current_step or (row["current_step"] if row else "resume")
        if update.reviewed_step:
            steps[update.reviewed_step] = update.status
        db.execute("INSERT INTO setup_state (id, current_step, steps) VALUES (1, ?, ?) "
                   "ON CONFLICT(id) DO UPDATE SET current_step = excluded.current_step, steps = excluded.steps",
                   (current, json.dumps(steps)))
    return {"current_step": current, "steps": steps}
