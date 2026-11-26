"""Páginas de tarefas (listagem, criação, edição, status e exclusão)."""

from datetime import date
from typing import Annotated

from fastapi import APIRouter, Form, Query, Request, status
from fastapi.responses import RedirectResponse, Response

from portal.application.dtos import TaskFilter, TaskInput
from portal.domain.entities import Priority, Task, TaskStatus, User
from portal.domain.exceptions import InvalidStatusTransitionError, ValidationError
from portal.presentation.dependencies import ContainerDep, CurrentUser
from portal.presentation.web.templating import render

router = APIRouter(prefix="/tasks", tags=["web: tarefas"])

FormField = Annotated[str, Form()]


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
    return _render_form(request, user, task=None, form=_empty_form(), errors={})


@router.post("")
def create_task(
    request: Request,
    user: CurrentUser,
    container: ContainerDep,
    title: FormField = "",
    description: FormField = "",
    priority: FormField = Priority.MEDIUM.value,
    due_date: FormField = "",
) -> Response:
    form = _form_dict(title, description, priority, due_date)
    try:
        container.create_task.execute(user.id, _to_input(form))
    except ValidationError as error:
        return _render_form(request, user, task=None, form=form, errors=error.errors)
    return _redirect_to_list("created")


@router.get("/{task_id}/edit")
def edit_task_page(
    request: Request, task_id: int, user: CurrentUser, container: ContainerDep
) -> Response:
    task = container.get_task.execute(user.id, task_id)
    return _render_form(request, user, task=task, form=_task_to_form(task), errors={})


@router.post("/{task_id}/edit")
def update_task(
    request: Request,
    task_id: int,
    user: CurrentUser,
    container: ContainerDep,
    title: FormField = "",
    description: FormField = "",
    priority: FormField = Priority.MEDIUM.value,
    due_date: FormField = "",
) -> Response:
    task = container.get_task.execute(user.id, task_id)
    form = _form_dict(title, description, priority, due_date)
    try:
        container.update_task.execute(user.id, task_id, _to_input(form))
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


def _empty_form() -> dict[str, str]:
    return _form_dict("", "", Priority.MEDIUM.value, "")


def _form_dict(title: str, description: str, priority: str, due_date: str) -> dict[str, str]:
    return {"title": title, "description": description, "priority": priority, "due_date": due_date}


def _task_to_form(task: Task) -> dict[str, str]:
    due = task.due_date.isoformat() if task.due_date else ""
    return _form_dict(task.title, task.description, task.priority.value, due)


def _to_input(form: dict[str, str]) -> TaskInput:
    return TaskInput(
        title=form["title"],
        description=form["description"],
        priority=form["priority"],
        due_date=_parse_date(form["due_date"]),
    )


def _parse_date(value: str) -> date | None:
    if not value.strip():
        return None
    try:
        return date.fromisoformat(value.strip())
    except ValueError:
        raise ValidationError({"due_date": "Data inválida. Use o formato AAAA-MM-DD."}) from None


def _render_form(
    request: Request,
    user: User,
    *,
    task: Task | None,
    form: dict[str, str],
    errors: dict[str, str],
) -> Response:
    return render(
        request,
        "tasks/form.html",
        {"user": user, "task": task, "form": form, "errors": errors},
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY if errors else status.HTTP_200_OK,
    )
