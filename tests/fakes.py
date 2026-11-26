"""Dublês de teste (fakes) para as portas do domínio e da aplicação."""

from dataclasses import replace
from datetime import datetime

from portal.application.ports import Clock, PasswordHasher
from portal.domain.entities import Task, User
from portal.domain.repositories import TaskRepository, UserRepository


class InMemoryUserRepository(UserRepository):
    def __init__(self) -> None:
        self._users: dict[int, User] = {}
        self._next_id = 1

    def add(self, user: User) -> User:
        saved = replace(user, id=self._next_id)
        self._users[saved.id] = saved
        self._next_id += 1
        return saved

    def get_by_id(self, user_id: int) -> User | None:
        return self._users.get(user_id)

    def get_by_email(self, email: str) -> User | None:
        return next((u for u in self._users.values() if u.email == email), None)


class InMemoryTaskRepository(TaskRepository):
    def __init__(self) -> None:
        self._tasks: dict[int, Task] = {}
        self._next_id = 1

    def add(self, task: Task) -> Task:
        saved = replace(task, id=self._next_id)
        self._tasks[saved.id] = saved
        self._next_id += 1
        return replace(saved)

    def update(self, task: Task) -> None:
        self._tasks[task.id] = replace(task)

    def delete(self, task_id: int) -> None:
        self._tasks.pop(task_id, None)

    def get_by_id(self, task_id: int) -> Task | None:
        task = self._tasks.get(task_id)
        return replace(task) if task else None

    def list_by_owner(self, owner_id: int) -> list[Task]:
        owned = [replace(t) for t in self._tasks.values() if t.owner_id == owner_id]
        return sorted(owned, key=lambda t: t.id, reverse=True)


class FakeHasher(PasswordHasher):
    def hash(self, password: str) -> str:
        return f"hashed::{password}"

    def verify(self, password: str, password_hash: str) -> bool:
        return password_hash == f"hashed::{password}"


class FixedClock(Clock):
    def __init__(self, current: datetime) -> None:
        self.current = current

    def now(self) -> datetime:
        return self.current
