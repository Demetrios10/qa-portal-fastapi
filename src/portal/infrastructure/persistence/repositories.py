"""Implementações SQLite das portas de repositório do domínio."""

import sqlite3
from dataclasses import replace
from datetime import date, datetime

from portal.domain.entities import Priority, Task, TaskStatus, User
from portal.domain.repositories import TaskRepository, UserRepository
from portal.infrastructure.persistence.database import SQLiteDatabase


class SQLiteUserRepository(UserRepository):
    def __init__(self, db: SQLiteDatabase) -> None:
        self._db = db

    def add(self, user: User) -> User:
        with self._db.connection() as conn:
            cursor = conn.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                (user.name, user.email, user.password_hash),
            )
        return replace(user, id=cursor.lastrowid)

    def get_by_id(self, user_id: int) -> User | None:
        return self._fetch_one("SELECT * FROM users WHERE id = ?", (user_id,))

    def get_by_email(self, email: str) -> User | None:
        return self._fetch_one("SELECT * FROM users WHERE email = ?", (email,))

    def _fetch_one(self, sql: str, params: tuple) -> User | None:
        with self._db.connection() as conn:
            row = conn.execute(sql, params).fetchone()
        return _row_to_user(row) if row else None


class SQLiteTaskRepository(TaskRepository):
    def __init__(self, db: SQLiteDatabase) -> None:
        self._db = db

    def add(self, task: Task) -> Task:
        with self._db.connection() as conn:
            cursor = conn.execute(
                """
                INSERT INTO tasks
                    (owner_id, title, description, priority, status, due_date,
                     created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    task.owner_id,
                    task.title,
                    task.description,
                    task.priority.value,
                    task.status.value,
                    _iso(task.due_date),
                    _iso(task.created_at),
                    _iso(task.updated_at),
                ),
            )
        return replace(task, id=cursor.lastrowid)

    def update(self, task: Task) -> None:
        with self._db.connection() as conn:
            conn.execute(
                """
                UPDATE tasks
                SET title = ?, description = ?, priority = ?, status = ?,
                    due_date = ?, updated_at = ?
                WHERE id = ?
                """,
                (
                    task.title,
                    task.description,
                    task.priority.value,
                    task.status.value,
                    _iso(task.due_date),
                    _iso(task.updated_at),
                    task.id,
                ),
            )

    def delete(self, task_id: int) -> None:
        with self._db.connection() as conn:
            conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))

    def get_by_id(self, task_id: int) -> Task | None:
        with self._db.connection() as conn:
            row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        return _row_to_task(row) if row else None

    def list_by_owner(self, owner_id: int) -> list[Task]:
        with self._db.connection() as conn:
            rows = conn.execute(
                "SELECT * FROM tasks WHERE owner_id = ? ORDER BY id DESC", (owner_id,)
            ).fetchall()
        return [_row_to_task(row) for row in rows]


def _iso(value: date | datetime | None) -> str | None:
    return value.isoformat() if value else None


def _row_to_user(row: sqlite3.Row) -> User:
    return User(
        id=row["id"],
        name=row["name"],
        email=row["email"],
        password_hash=row["password_hash"],
    )


def _row_to_task(row: sqlite3.Row) -> Task:
    return Task(
        id=row["id"],
        owner_id=row["owner_id"],
        title=row["title"],
        description=row["description"],
        priority=Priority(row["priority"]),
        status=TaskStatus(row["status"]),
        due_date=date.fromisoformat(row["due_date"]) if row["due_date"] else None,
        created_at=datetime.fromisoformat(row["created_at"]),
        updated_at=datetime.fromisoformat(row["updated_at"]) if row["updated_at"] else None,
    )
