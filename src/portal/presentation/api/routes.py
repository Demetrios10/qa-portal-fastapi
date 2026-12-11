"""API REST: mesma regra de negócio da interface web, exposta em JSON.

Erros de domínio são convertidos em HTTP pelos handlers em `errors.py`.
"""

from dataclasses import asdict
from typing import Annotated

from fastapi import APIRouter, Query, Response, status

from portal.application.dtos import RegisterUserInput, TaskFilter, TaskInput
from portal.domain.entities import TaskStatus
from portal.presentation.api.schemas import (
    RegisterRequest,
    StatusRequest,
    SummaryResponse,
    TaskListResponse,
    TaskRequest,
    TaskResponse,
    TokenRequest,
    TokenResponse,
    UserResponse,
)
from portal.presentation.dependencies import ApiUser, ContainerDep

router = APIRouter(prefix="/api", tags=["api"])


@router.post("/auth/register", status_code=status.HTTP_201_CREATED)
def register(body: RegisterRequest, container: ContainerDep) -> UserResponse:
    user = container.register_user.execute(RegisterUserInput(body.name, body.email, body.password))
    return UserResponse(id=user.id, name=user.name, email=user.email)


@router.post("/auth/token")
def create_token(body: TokenRequest, container: ContainerDep) -> TokenResponse:
    user = container.authenticate_user.execute(body.email, body.password)
    return TokenResponse(access_token=container.token_signer.sign(user.id))


@router.get("/me")
def me(user: ApiUser) -> UserResponse:
    return UserResponse(id=user.id, name=user.name, email=user.email)


@router.get("/tasks")
def list_tasks(
    user: ApiUser,
    container: ContainerDep,
    status_filter: Annotated[TaskStatus | None, Query(alias="status")] = None,
    q: str = "",
    overdue: bool = False,
) -> TaskListResponse:
    task_filter = TaskFilter(status=status_filter, search=q, overdue_only=overdue)
    result = container.list_tasks.execute(user.id, task_filter)
    today = container.clock.now().date()
    return TaskListResponse(
        items=[TaskResponse.from_entity(task, today) for task in result.tasks],
        summary=SummaryResponse(**asdict(result.summary)),
    )


@router.post("/tasks", status_code=status.HTTP_201_CREATED)
def create_task(body: TaskRequest, user: ApiUser, container: ContainerDep) -> TaskResponse:
    task = container.create_task.execute(user.id, _to_input(body))
    return TaskResponse.from_entity(task, container.clock.now().date())


@router.get("/tasks/{task_id}")
def get_task(task_id: int, user: ApiUser, container: ContainerDep) -> TaskResponse:
    task = container.get_task.execute(user.id, task_id)
    return TaskResponse.from_entity(task, container.clock.now().date())


@router.put("/tasks/{task_id}")
def update_task(
    task_id: int, body: TaskRequest, user: ApiUser, container: ContainerDep
) -> TaskResponse:
    task = container.update_task.execute(user.id, task_id, _to_input(body))
    return TaskResponse.from_entity(task, container.clock.now().date())


@router.patch("/tasks/{task_id}/status")
def change_status(
    task_id: int, body: StatusRequest, user: ApiUser, container: ContainerDep
) -> TaskResponse:
    task = container.change_task_status.execute(user.id, task_id, body.status)
    return TaskResponse.from_entity(task, container.clock.now().date())


@router.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, user: ApiUser, container: ContainerDep) -> Response:
    container.delete_task.execute(user.id, task_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


def _to_input(body: TaskRequest) -> TaskInput:
    return TaskInput(
        title=body.title,
        description=body.description,
        priority=body.priority,
        due_date=body.due_date,
    )
