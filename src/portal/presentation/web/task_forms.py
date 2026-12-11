"""Dados do formulário de tarefas e conversão para a camada de aplicação."""

from dataclasses import dataclass
from datetime import date
from typing import Annotated, Self

from fastapi import Depends, Form

from portal.application.dtos import TaskInput
from portal.domain.entities import Priority, Task
from portal.domain.exceptions import ValidationError

FormField = Annotated[str, Form()]
DEFAULT_PRIORITY = Priority.MEDIUM.value


@dataclass(frozen=True, slots=True)
class TaskForm:
    """Mantém os valores digitados, inclusive quando a validação falha."""

    title: str = ""
    description: str = ""
    priority: str = DEFAULT_PRIORITY
    due_date: str = ""

    @classmethod
    def from_task(cls, task: Task) -> Self:
        return cls(
            title=task.title,
            description=task.description,
            priority=task.priority.value,
            due_date=task.due_date.isoformat() if task.due_date else "",
        )

    def to_input(self) -> TaskInput:
        return TaskInput(
            title=self.title,
            description=self.description,
            priority=self.priority,
            due_date=_parse_due_date(self.due_date),
        )


def _read_task_form(
    title: FormField = "",
    description: FormField = "",
    priority: FormField = DEFAULT_PRIORITY,
    due_date: FormField = "",
) -> TaskForm:
    return TaskForm(title=title, description=description, priority=priority, due_date=due_date)


def _parse_due_date(value: str) -> date | None:
    value = value.strip()
    if not value:
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise ValidationError({"due_date": "Data inválida. Use o formato AAAA-MM-DD."}) from None


SubmittedTaskForm = Annotated[TaskForm, Depends(_read_task_form)]
