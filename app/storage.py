"""Хранилище задач на SQLite.

Схема таблицы tasks (по ТЗ):
    id         INTEGER PRIMARY KEY AUTOINCREMENT
    chat_id    INTEGER  — Telegram chat_id
    text       TEXT     — текст задачи
    created_at TEXT     — дата создания в ISO8601 (UTC)
    done       INTEGER  — 0 (активна) / 1 (выполнена)
"""

import sqlite3
from datetime import datetime, timezone

_CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_id INTEGER NOT NULL,
    text TEXT NOT NULL,
    created_at TEXT NOT NULL,
    done INTEGER NOT NULL DEFAULT 0
)
"""


def _connect(db_path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: str) -> None:
    """Создаёт таблицу tasks, если её ещё нет."""
    with _connect(db_path) as conn:
        conn.execute(_CREATE_TABLE_SQL)


def add_task(db_path: str, chat_id: int, text: str) -> int:
    """Добавляет задачу и возвращает её id."""
    created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with _connect(db_path) as conn:
        cursor = conn.execute(
            "INSERT INTO tasks (chat_id, text, created_at, done) VALUES (?, ?, ?, 0)",
            (chat_id, text, created_at),
        )
        return cursor.lastrowid


def list_open_tasks(db_path: str, chat_id: int) -> list[sqlite3.Row]:
    """Возвращает невыполненные задачи чата (старые первыми)."""
    with _connect(db_path) as conn:
        rows = conn.execute(
            "SELECT id, text, created_at FROM tasks "
            "WHERE chat_id = ? AND done = 0 ORDER BY id",
            (chat_id,),
        ).fetchall()
    return rows


def complete_task(db_path: str, chat_id: int, task_id: int) -> bool:
    """Помечает задачу выполненной. Возвращает True, если задача нашлась."""
    with _connect(db_path) as conn:
        cursor = conn.execute(
            "UPDATE tasks SET done = 1 WHERE id = ? AND chat_id = ? AND done = 0",
            (task_id, chat_id),
        )
        return cursor.rowcount > 0
