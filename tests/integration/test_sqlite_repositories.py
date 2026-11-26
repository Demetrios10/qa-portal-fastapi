from datetime import date, datetime

import pytest

from portal.domain.entities import Priority, Task, TaskStatus, User
from portal.infrastructure.persistence.database import SQLiteDatabase
from portal.infrastructure.persistence.repositories import (
    SQLiteTaskRepository,
    SQLiteUserRepository,
)


@pytest.fixture
def db(tmp_path):
    database = SQLiteDatabase(str(tmp_path / "test.db"))
    database.create_schema()
    return database


@pytest.fixture
def owner(db):
    return SQLiteUserRepository(db).add(User("Ana", "ana@example.com", "hash"))


def test_user_roundtrip(db):
    users = SQLiteUserRepository(db)
    saved = users.add(User("Ana", "ana@example.com", "hash"))

    assert users.get_by_id(saved.id) == saved
    assert users.get_by_email("ana@example.com") == saved
    assert users.get_by_email("outro@example.com") is None


def test_email_is_unique(db):
    users = SQLiteUserRepository(db)
    users.add(User("Ana", "ana@example.com", "hash"))
    with pytest.raises(Exception, match="UNIQUE"):
        users.add(User("Ana 2", "ana@example.com", "hash"))


def test_task_crud_roundtrip(db, owner):
    tasks = SQLiteTaskRepository(db)
    task = Task.create(
        owner_id=owner.id,
        title="Smoke test",
        description="Release 1.2",
        priority=Priority.HIGH,
        due_date=date(2026, 12, 1),
        now=datetime(2026, 11, 26, 10, 0),
    )

    saved = tasks.add(task)
    assert tasks.get_by_id(saved.id) == saved

    saved.change_status(TaskStatus.IN_PROGRESS, now=datetime(2026, 11, 27))
    tasks.update(saved)
    assert tasks.get_by_id(saved.id).status is TaskStatus.IN_PROGRESS

    tasks.delete(saved.id)
    assert tasks.get_by_id(saved.id) is None


def test_list_by_owner_returns_newest_first(db, owner):
    tasks = SQLiteTaskRepository(db)
    now = datetime(2026, 11, 26)
    for title in ("Primeira", "Segunda"):
        tasks.add(
            Task.create(
                owner_id=owner.id,
                title=title,
                description="",
                priority=Priority.LOW,
                due_date=None,
                now=now,
            )
        )

    assert [t.title for t in tasks.list_by_owner(owner.id)] == ["Segunda", "Primeira"]
    assert tasks.list_by_owner(999) == []
