"""Páginas de tarefas (listagem, criação, edição, status e exclusão)."""

from typing import Annotated

from fastapi import APIRouter, Query, Request, status
from fastapi.responses import RedirectResponse, Response

from portal.application.dtos import TaskFilter
from portal.domain.entities import Task, TaskStatus, User
from portal.domain.exceptions import InvalidStatusTransitionError, ValidationError
from portal.presentation.dependencies import ContainerDep, CurrentUser
from portal.presentation.web.task_forms import FormField, SubmittedTaskForm, TaskForm
from portal.presentation.web.templating import render

router = APIRouter(prefix="/tasks", tags=["web: tarefas"])


@router.get("")
def list_tasks(
    request: Request,
    user: CurrentUser,
    container: ContainerDep,
    status_filter: Annotated[str, Query(alias="status")] = "",
    q: str = "",
    overdue: bool = False,
) -> Response:
    selected_status = _parse_status_filter(status_filter)
    task_filter = TaskFilter(status=selected_status, search=q, overdue_only=overdue)
    result = container.list_tasks.execute(user.id, task_filter)
    return render(
        request,
        "tasks/list.html",
        {
            "user": user,
            "result": result,
            "filters": {
                "status": selected_status.value if selected_status else "",
                "q": q,
                "overdue": overdue,
            },
        },
    )


@router.get("/new")
def new_task_page(request: Request, user: CurrentUser) -> Response:
    return _render_form(request, user, task=None, form=TaskForm(), errors={})


@router.post("")
def create_task(
    request: Request,
    user: CurrentUser,
    container: ContainerDep,
    form: SubmittedTaskForm,
) -> Response:
    try:
        container.create_task.execute(user.id, form.to_input())
    except ValidationError as error:
        return _render_form(request, user, task=None, form=form, errors=error.errors)
    return _redirect_to_list("created")


@router.get("/{task_id}/edit")
def edit_task_page(
    request: Request, task_id: int, user: CurrentUser, container: ContainerDep
) -> Response:
    task = container.get_task.execute(user.id, task_id)
    return _render_form(request, user, task=task, form=TaskForm.from_task(task), errors={})


@router.post("/{task_id}/edit")
def update_task(
    request: Request,
    task_id: int,
    user: CurrentUser,
    container: ContainerDep,
    form: SubmittedTaskForm,
) -> Response:
    task = container.get_task.execute(user.id, task_id)
    try:
        container.update_task.execute(user.id, task_id, form.to_input())
    except ValidationError as error:
        return _render_form(request, user, task=task, form=form, errors=error.errors)
    return _redirect_to_list("updated")


@router.post("/{task_id}/status")
def change_status(
    task_id: int,
    user: CurrentUser,
    container: ContainerDep,
    new_status: FormField = "",
) -> Response:
    try:
        container.change_task_status.execute(user.id, task_id, new_status)
    except (InvalidStatusTransitionError, ValidationError):
        return RedirectResponse(
            "/tasks?error=invalid_transition",
            status_code=status.HTTP_303_SEE_OTHER,
        )
    return _redirect_to_list("status_changed")


@router.post("/{task_id}/delete")
def delete_task(task_id: int, user: CurrentUser, container: ContainerDep) -> Response:
    container.delete_task.execute(user.id, task_id)
    return _redirect_to_list("deleted")


# ---------- helpers ----------


def _parse_status_filter(value: str) -> TaskStatus | None:
    try:
        return TaskStatus(value) if value else None
    except ValueError:
        return None


def _redirect_to_list(message: str) -> Response:
    return RedirectResponse(f"/tasks?message={message}", status_code=status.HTTP_303_SEE_OTHER)


def _render_form(
    request: Request,
    user: User,
    *,
    task: Task | None,
    form: TaskForm,
    errors: dict[str, str],
) -> Response:
    return render(
        request,
        "tasks/form.html",
        {"user": user, "task": task, "form": form, "errors": errors},
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY if errors else status.HTTP_200_OK,
    )
