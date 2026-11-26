"""Contratos (schemas) da API REST."""

from datetime import date, datetime

from pydantic import BaseModel, Field

from portal.domain.entities import Task, TaskStatus


class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str


class UserResponse(BaseModel):
    id: int
    name: str
    email: str


class TokenRequest(BaseModel):
    email: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TaskRequest(BaseModel):
    title: str
    description: str = ""
    priority: str = Field(default="medium", examples=["low", "medium", "high"])
    due_date: date | None = None


class StatusRequest(BaseModel):
    status: str = Field(examples=[s.value for s in TaskStatus])


class TaskResponse(BaseModel):
    id: int
    title: str
    description: str
    priority: str
    status: str
    due_date: date | None
    overdue: bool
    allowed_transitions: list[str]
    created_at: datetime
    updated_at: datetime | None

    @classmethod
    def from_entity(cls, task: Task, today: date) -> "TaskResponse":
        return cls(
            id=task.id,
            title=task.title,
            description=task.description,
            priority=task.priority.value,
            status=task.status.value,
            due_date=task.due_date,
            overdue=task.is_overdue(today),
            allowed_transitions=[s.value for s in task.allowed_transitions()],
            created_at=task.created_at,
            updated_at=task.updated_at,
        )


class SummaryResponse(BaseModel):
    total: int
    todo: int
    in_progress: int
    done: int
    overdue: int


class TaskListResponse(BaseModel):
    items: list[TaskResponse]
    summary: SummaryResponse
