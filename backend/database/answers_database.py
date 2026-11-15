"""Answer bank: each wording can have a reusable answer and application-specific answers."""
from database.connection_database import connect, now_text, rows
from normalization.label_normalize import clean_label


def list_answers() -> list[dict]:
    with connect() as db:
        return rows(db.execute('SELECT * FROM answers ORDER BY question COLLATE NOCASE, scope, context_key'))


def for_application(application_id: int | None) -> list[dict]:
    allowed = {'', f'application:{application_id}'}
    return sorted((a for a in list_answers() if a['scope'] in allowed), key=lambda a: not bool(a['scope']))


def save_answer(question: str, answer: str, source: str = 'Typed in the app', *,
                scope: str = '', context_key: str = '', source_url: str = '') -> dict:
    question, answer = question.strip(), answer.strip()
    wording = clean_label(question)
    if not wording or not answer:
        raise ValueError('A saved answer needs both a question and an answer.')
    with connect() as db:
        db.execute('''INSERT INTO answers (question, question_norm, answer, source, updated_at, scope, context_key, source_url)
                      VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                      ON CONFLICT(question_norm, scope, context_key) DO UPDATE SET question=excluded.question,
                      answer=excluded.answer, source=excluded.source, updated_at=excluded.updated_at,
                      source_url=excluded.source_url''',
                   (question, wording, answer, source, now_text(), scope, context_key, source_url))
        return dict(db.execute('SELECT * FROM answers WHERE question_norm=? AND scope=? AND context_key=?',
                               (wording, scope, context_key)).fetchone())


def update_answer(answer_id: int, question: str, answer: str) -> dict:
    question, answer = question.strip(), answer.strip()
    if not clean_label(question) or not answer:
        raise ValueError('A saved answer needs both a question and an answer.')
    with connect() as db:
        row = db.execute('SELECT * FROM answers WHERE id=?', (answer_id,)).fetchone()
        if row is None:
            raise KeyError('That answer no longer exists.')
        duplicate = db.execute('SELECT id FROM answers WHERE question_norm=? AND scope=? AND context_key=? AND id!=?',
                               (clean_label(question), row['scope'], row['context_key'], answer_id)).fetchone()
        if duplicate:
            raise ValueError('An answer already exists for that question in this context. Edit that answer instead.')
        db.execute('UPDATE answers SET question=?, question_norm=?, answer=?, updated_at=? WHERE id=?',
                   (question, clean_label(question), answer, now_text(), answer_id))
        return dict(db.execute('SELECT * FROM answers WHERE id=?', (answer_id,)).fetchone())


def delete_answer(answer_id: int) -> None:
    with connect() as db:
        db.execute('DELETE FROM answers WHERE id=?', (answer_id,))
