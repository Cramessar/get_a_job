"""Preserve existing answer IDs while allowing the same wording in separate contexts."""

def migrate_answers(db):
    columns = {row['name'] for row in db.execute('PRAGMA table_info(answers)')}
    if 'scope' in columns:
        return
    db.execute('BEGIN IMMEDIATE')
    if 'scope' in {row['name'] for row in db.execute('PRAGMA table_info(answers)')}:
        return  # another connection completed the migration while this one waited
    db.execute('''CREATE TABLE answers_scoped (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        question TEXT NOT NULL, question_norm TEXT NOT NULL, answer TEXT NOT NULL,
        source TEXT NOT NULL DEFAULT '', updated_at TEXT NOT NULL,
        scope TEXT NOT NULL DEFAULT '', context_key TEXT NOT NULL DEFAULT '',
        source_url TEXT NOT NULL DEFAULT '', UNIQUE(question_norm, scope, context_key))''')
    db.execute('''INSERT INTO answers_scoped (id, question, question_norm, answer, source, updated_at)
                  SELECT id, question, question_norm, answer, source, updated_at FROM answers''')
    db.execute('DROP TABLE answers')
    db.execute('ALTER TABLE answers_scoped RENAME TO answers')
