"""QuestionComponent persistence: SQLite-backed question repository.

Implements the data-durability requirement (ASR-1) by storing questions in a
SQLite database with a stable schema.
"""

from __future__ import annotations

import json
import os
import sqlite3
from typing import List, Optional

from space_fractions.questions.models import Question

_SCHEMA = """
CREATE TABLE IF NOT EXISTS questions (
    id TEXT PRIMARY KEY,
    prompt TEXT NOT NULL,
    options TEXT NOT NULL,
    answer TEXT NOT NULL,
    topic TEXT NOT NULL DEFAULT 'general'
);
"""

DB_FILENAME = "space_fractions.db"


def default_data_dir() -> str:
    """Return the per-user data directory for Space Fractions.

    On Windows this is ``%APPDATA%\\SpaceFractions``; on other platforms it is
    ``~/.space_fractions``. The directory is created if it does not exist.
    """
    if os.name == "nt":
        base = os.environ.get("APPDATA")
        if base:
            data_dir = os.path.join(base, "SpaceFractions")
        else:
            data_dir = os.path.join(os.path.expanduser("~"), "SpaceFractions")
    else:
        data_dir = os.path.join(os.path.expanduser("~"), ".space_fractions")
    os.makedirs(data_dir, exist_ok=True)
    return data_dir


def default_db_path() -> str:
    """Resolve the database path, honouring SPACE_FRACTIONS_DB if set.

    Returns the value of ``SPACE_FRACTIONS_DB`` when present, otherwise the
    default per-user data directory joined with ``space_fractions.db``.
    """
    override = os.environ.get("SPACE_FRACTIONS_DB")
    if override:
        return override
    return os.path.join(default_data_dir(), DB_FILENAME)


class QuestionRepository:
    """CRUD access to the question store."""

    def __init__(self, db_path: str):
        self.db_path = db_path
        self._conn = sqlite3.connect(db_path)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA foreign_keys = ON")
        self._create_schema()

    def _create_schema(self) -> None:
        self._conn.execute(_SCHEMA)
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()

    def __enter__(self) -> "QuestionRepository":
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    # -- helpers ---------------------------------------------------------

    @staticmethod
    def _encode_options(options: List[str]) -> str:
        return json.dumps(options)

    @staticmethod
    def _decode_options(raw: str) -> List[str]:
        return json.loads(raw)

    def _row_to_question(self, row: sqlite3.Row) -> Question:
        return Question(
            id=row["id"],
            prompt=row["prompt"],
            options=self._decode_options(row["options"]),
            answer=row["answer"],
            topic=row["topic"],
        )

    # -- CRUD ------------------------------------------------------------

    def add(self, question: Question) -> Question:
        self._conn.execute(
            "INSERT INTO questions (id, prompt, options, answer, topic) "
            "VALUES (?, ?, ?, ?, ?)",
            (
                question.id,
                question.prompt,
                self._encode_options(question.options),
                question.answer,
                question.topic,
            ),
        )
        self._conn.commit()
        return question

    def update(self, question: Question) -> bool:
        cur = self._conn.execute(
            "UPDATE questions SET prompt = ?, options = ?, answer = ?, topic = ? "
            "WHERE id = ?",
            (
                question.prompt,
                self._encode_options(question.options),
                question.answer,
                question.topic,
                question.id,
            ),
        )
        self._conn.commit()
        return cur.rowcount > 0

    def delete(self, question_id: str) -> bool:
        cur = self._conn.execute("DELETE FROM questions WHERE id = ?", (question_id,))
        self._conn.commit()
        return cur.rowcount > 0

    def get(self, question_id: str) -> Optional[Question]:
        row = self._conn.execute(
            "SELECT id, prompt, options, answer, topic FROM questions WHERE id = ?",
            (question_id,),
        ).fetchone()
        if row is None:
            return None
        return self._row_to_question(row)

    def all(self) -> List[Question]:
        rows = self._conn.execute(
            "SELECT id, prompt, options, answer, topic FROM questions ORDER BY id"
        ).fetchall()
        return [self._row_to_question(r) for r in rows]

    def count(self) -> int:
        return self._conn.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
