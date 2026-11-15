"""Saves and reads the answer bank: one saved answer per question wording."""
from database.connection_database import connect, now_text, rows
from normalization.label_normalize import clean_label


def list_answers() -> list[dict]:
    with connect() as db:
        return rows(db.execute("SELECT * FROM answers ORDER BY question COLLATE NOCASE"))


def save_answer(question: str, answer: str, source: str = "Typed in the app") -> dict:
    """Adds the answer, or replaces the one already saved for the same wording."""
    question, answer = question.strip(), answer.strip()
    wording = clean_label(question)
    if not wording or not answer:
        raise ValueError("A saved answer needs both a question and an answer.")
    with connect() as db:
        db.execute(
            "INSERT INTO answers (question, question_norm, answer, source, updated_at) VALUES (?, ?, ?, ?, ?) "
            "ON CONFLICT(question_norm) DO UPDATE SET question = excluded.question, answer = excluded.answer, "
            "source = excluded.source, updated_at = excluded.updated_at",
            (question, wording, answer, source, now_text()),
        )
        return dict(db.execute("SELECT * FROM answers WHERE question_norm = ?", (wording,)).fetchone())


def delete_answer(answer_id: int) -> None:
    with connect() as db:
        db.execute("DELETE FROM answers WHERE id = ?", (answer_id,))
