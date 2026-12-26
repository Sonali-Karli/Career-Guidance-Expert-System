"""SQLite persistence for one local student's profile and assessment history."""

from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator


def connect(db_path: Path | str) -> sqlite3.Connection:
    connection = sqlite3.connect(str(db_path), timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


@contextmanager
def _connection(db_path: Path | str) -> Iterator[sqlite3.Connection]:
    connection = connect(db_path)
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def initialize_database(db_path: Path | str) -> None:
    with _connection(db_path) as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS student_profiles (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                profile_json TEXT NOT NULL,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS assessments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_json TEXT NOT NULL,
                answers_json TEXT NOT NULL,
                result_json TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            """
        )


def save_profile(db_path: Path | str, profile: dict[str, Any]) -> None:
    payload = json.dumps(profile, ensure_ascii=False)
    with _connection(db_path) as connection:
        connection.execute(
            """INSERT INTO student_profiles (id, profile_json) VALUES (1, ?)
               ON CONFLICT(id) DO UPDATE SET
                 profile_json = excluded.profile_json,
                 updated_at = CURRENT_TIMESTAMP""",
            (payload,),
        )


def get_profile(db_path: Path | str) -> dict[str, Any] | None:
    with _connection(db_path) as connection:
        row = connection.execute(
            "SELECT profile_json FROM student_profiles WHERE id = ?", (1,)
        ).fetchone()
    return json.loads(row["profile_json"]) if row else None


def delete_profile(db_path: Path | str) -> None:
    with _connection(db_path) as connection:
        connection.execute("DELETE FROM student_profiles WHERE id = ?", (1,))


def save_assessment(
    db_path: Path | str,
    profile: dict[str, Any],
    answers: dict[str, Any],
    result: dict[str, Any],
) -> int:
    with _connection(db_path) as connection:
        cursor = connection.execute(
            """INSERT INTO assessments (profile_json, answers_json, result_json)
               VALUES (?, ?, ?)""",
            tuple(
                json.dumps(value, ensure_ascii=False)
                for value in (profile, answers, result)
            ),
        )
        return int(cursor.lastrowid)


def get_assessment(db_path: Path | str, assessment_id: int) -> dict[str, Any] | None:
    with _connection(db_path) as connection:
        row = connection.execute(
            "SELECT * FROM assessments WHERE id = ?", (assessment_id,)
        ).fetchone()
    if not row:
        return None
    return {
        "id": row["id"],
        "created_at": row["created_at"],
        "profile": json.loads(row["profile_json"]),
        "answers": json.loads(row["answers_json"]),
        "result": json.loads(row["result_json"]),
    }


def list_assessments(db_path: Path | str) -> list[dict[str, Any]]:
    with _connection(db_path) as connection:
        rows = connection.execute(
            "SELECT id, profile_json, answers_json, result_json, created_at "
            "FROM assessments ORDER BY created_at DESC, id DESC"
        ).fetchall()
    return [
        {
            "id": row["id"],
            "profile": json.loads(row["profile_json"]),
            "answers": json.loads(row["answers_json"]),
            "result": json.loads(row["result_json"]),
            "created_at": row["created_at"],
        }
        for row in rows
    ]


def delete_assessment(db_path: Path | str, assessment_id: int) -> bool:
    with _connection(db_path) as connection:
        cursor = connection.execute("DELETE FROM assessments WHERE id = ?", (assessment_id,))
        return cursor.rowcount > 0


def clear_assessments(db_path: Path | str) -> int:
    with _connection(db_path) as connection:
        cursor = connection.execute("DELETE FROM assessments")
        return cursor.rowcount
