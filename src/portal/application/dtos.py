"""Objetos de entrada e saída dos casos de uso."""

from dataclasses import dataclass
from datetime import date

from portal.domain.entities import Task, TaskStatus


@dataclass(frozen=True)
class RegisterUserInput:
    name: str
    email: str
    password: str


@dataclass(frozen=True)
class TaskInput:
    title: str
    description: str
    priority: str
    due_date: date | None


@dataclass(frozen=True)
class TaskFilter:
    status: TaskStatus | None = None
    search: str = ""
    overdue_only: bool = False


@dataclass(frozen=True)
class TaskSummary:
    total: int
    todo: int
    in_progress: int
    done: int
    overdue: int


@dataclass(frozen=True)
class TaskListResult:
    tasks: list[Task]
    summary: TaskSummary
