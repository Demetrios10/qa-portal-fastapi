"""Entidades e regras de negócio do portal.

Esta camada não conhece banco de dados, web ou frameworks: só Python puro.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date, datetime
from enum import StrEnum

from portal.domain.exceptions import InvalidStatusTransitionError, ValidationError

TITLE_MIN_LENGTH = 3
TITLE_MAX_LENGTH = 100
DESCRIPTION_MAX_LENGTH = 500
NAME_MIN_LENGTH = 2
NAME_MAX_LENGTH = 80
PASSWORD_MIN_LENGTH = 8

_EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class Priority(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

    @classmethod
    def parse(cls, value: str) -> Priority:
        try:
            return cls(value)
        except ValueError:
            raise ValidationError({"priority": "Prioridade inválida."}) from None


class TaskStatus(StrEnum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"

    @classmethod
    def parse(cls, value: str) -> TaskStatus:
        try:
            return cls(value)
        except ValueError:
            raise ValidationError({"status": "Status inválido."}) from None


# Fluxo permitido: pendente -> em andamento -> concluída; concluída pode ser reaberta.
_ALLOWED_TRANSITIONS: dict[TaskStatus, tuple[TaskStatus, ...]] = {
    TaskStatus.TODO: (TaskStatus.IN_PROGRESS,),
    TaskStatus.IN_PROGRESS: (TaskStatus.DONE, TaskStatus.TODO),
    TaskStatus.DONE: (TaskStatus.TODO,),
}


@dataclass
class User:
    name: str
    email: str
    password_hash: str
    id: int | None = None

    @staticmethod
    def normalize_email(email: str) -> str:
        return email.strip().lower()

    @staticmethod
    def validate_registration(name: str, email: str, password: str) -> None:
        errors: dict[str, str] = {}

        if not NAME_MIN_LENGTH <= len(name.strip()) <= NAME_MAX_LENGTH:
            errors["name"] = (
                f"O nome deve ter entre {NAME_MIN_LENGTH} e {NAME_MAX_LENGTH} caracteres."
            )
        if not _EMAIL_PATTERN.match(email.strip()):
            errors["email"] = "Informe um e-mail válido."
        if not _is_strong_password(password):
            errors["password"] = (
                f"A senha deve ter no mínimo {PASSWORD_MIN_LENGTH} caracteres, "
                "com pelo menos uma letra e um número."
            )

        if errors:
            raise ValidationError(errors)


def _is_strong_password(password: str) -> bool:
    has_letter = any(char.isalpha() for char in password)
    has_digit = any(char.isdigit() for char in password)
    return len(password) >= PASSWORD_MIN_LENGTH and has_letter and has_digit


@dataclass
class Task:
    owner_id: int
    title: str
    description: str
    priority: Priority
    due_date: date | None
    created_at: datetime
    status: TaskStatus = TaskStatus.TODO
    id: int | None = None
    updated_at: datetime | None = field(default=None)

    @classmethod
    def create(
        cls,
        *,
        owner_id: int,
        title: str,
        description: str,
        priority: Priority,
        due_date: date | None,
        now: datetime,
    ) -> Task:
        _validate_task_fields(title, description, due_date, today=now.date(), check_past_due=True)
        return cls(
            owner_id=owner_id,
            title=title.strip(),
            description=description.strip(),
            priority=priority,
            due_date=due_date,
            created_at=now,
        )

    def edit(
        self,
        *,
        title: str,
        description: str,
        priority: Priority,
        due_date: date | None,
        now: datetime,
    ) -> None:
        # Uma data já salva pode ficar no passado; só bloqueamos se ela for alterada.
        due_date_changed = due_date != self.due_date
        _validate_task_fields(
            title, description, due_date, today=now.date(), check_past_due=due_date_changed
        )
        self.title = title.strip()
        self.description = description.strip()
        self.priority = priority
        self.due_date = due_date
        self.updated_at = now

    def allowed_transitions(self) -> tuple[TaskStatus, ...]:
        return _ALLOWED_TRANSITIONS[self.status]

    def change_status(self, new_status: TaskStatus, now: datetime) -> None:
        if new_status not in self.allowed_transitions():
            raise InvalidStatusTransitionError(self.status.value, new_status.value)
        self.status = new_status
        self.updated_at = now

    def is_overdue(self, today: date) -> bool:
        return (
            self.due_date is not None
            and self.status is not TaskStatus.DONE
            and self.due_date < today
        )


def _validate_task_fields(
    title: str,
    description: str,
    due_date: date | None,
    *,
    today: date,
    check_past_due: bool,
) -> None:
    errors: dict[str, str] = {}

    if not TITLE_MIN_LENGTH <= len(title.strip()) <= TITLE_MAX_LENGTH:
        errors["title"] = (
            f"O título deve ter entre {TITLE_MIN_LENGTH} e {TITLE_MAX_LENGTH} caracteres."
        )
    if len(description.strip()) > DESCRIPTION_MAX_LENGTH:
        errors["description"] = (
            f"A descrição deve ter no máximo {DESCRIPTION_MAX_LENGTH} caracteres."
        )
    if check_past_due and due_date is not None and due_date < today:
        errors["due_date"] = "A data limite não pode estar no passado."

    if errors:
        raise ValidationError(errors)
