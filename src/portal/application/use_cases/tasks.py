"""Casos de uso de tarefas.

Cada classe tem uma única responsabilidade e recebe suas dependências
pelo construtor (injeção de dependência), o que facilita os testes.
"""

from datetime import date

from portal.application.dtos import TaskFilter, TaskInput, TaskListResult, TaskSummary
from portal.application.ports import Clock
from portal.domain.entities import Priority, Task, TaskStatus
from portal.domain.exceptions import TaskNotFoundError
from portal.domain.repositories import TaskRepository


class _TaskUseCase:
    def __init__(self, tasks: TaskRepository, clock: Clock) -> None:
        self._tasks = tasks
        self._clock = clock

    def _get_owned_task(self, owner_id: int, task_id: int) -> Task:
        task = self._tasks.get_by_id(task_id)
        # Tarefa de outro usuário é tratada como inexistente (não vaza informação).
        if task is None or task.owner_id != owner_id:
            raise TaskNotFoundError(task_id)
        return task


class CreateTask(_TaskUseCase):
    def execute(self, owner_id: int, data: TaskInput) -> Task:
        task = Task.create(
            owner_id=owner_id,
            title=data.title,
            description=data.description,
            priority=Priority.parse(data.priority),
            due_date=data.due_date,
            now=self._clock.now(),
        )
        return self._tasks.add(task)


class GetTask(_TaskUseCase):
    def execute(self, owner_id: int, task_id: int) -> Task:
        return self._get_owned_task(owner_id, task_id)


class UpdateTask(_TaskUseCase):
    def execute(self, owner_id: int, task_id: int, data: TaskInput) -> Task:
        task = self._get_owned_task(owner_id, task_id)
        task.edit(
            title=data.title,
            description=data.description,
            priority=Priority.parse(data.priority),
            due_date=data.due_date,
            now=self._clock.now(),
        )
        self._tasks.update(task)
        return task


class ChangeTaskStatus(_TaskUseCase):
    def execute(self, owner_id: int, task_id: int, new_status: str) -> Task:
        task = self._get_owned_task(owner_id, task_id)
        task.change_status(TaskStatus.parse(new_status), now=self._clock.now())
        self._tasks.update(task)
        return task


class DeleteTask(_TaskUseCase):
    def execute(self, owner_id: int, task_id: int) -> None:
        self._get_owned_task(owner_id, task_id)
        self._tasks.delete(task_id)


class ListTasks(_TaskUseCase):
    def execute(self, owner_id: int, task_filter: TaskFilter | None = None) -> TaskListResult:
        task_filter = task_filter or TaskFilter()
        all_tasks = self._tasks.list_by_owner(owner_id)
        today = self._clock.now().date()

        return TaskListResult(
            tasks=[task for task in all_tasks if _matches(task, task_filter, today)],
            summary=_summarize(all_tasks, today),
        )


def _matches(task: Task, task_filter: TaskFilter, today: date) -> bool:
    if task_filter.status is not None and task.status is not task_filter.status:
        return False
    if task_filter.overdue_only and not task.is_overdue(today):
        return False
    term = task_filter.search.strip().lower()
    return not term or term in task.title.lower() or term in task.description.lower()


def _summarize(tasks: list[Task], today: date) -> TaskSummary:
    def count(status: TaskStatus) -> int:
        return sum(1 for task in tasks if task.status is status)

    return TaskSummary(
        total=len(tasks),
        todo=count(TaskStatus.TODO),
        in_progress=count(TaskStatus.IN_PROGRESS),
        done=count(TaskStatus.DONE),
        overdue=sum(1 for task in tasks if task.is_overdue(today)),
    )
