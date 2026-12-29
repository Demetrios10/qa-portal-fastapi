"""Regressões independentes da contagem por estado."""

from datetime import datetime

from portal.application.dtos import TaskFilter, TaskInput
from portal.application.use_cases.tasks import ChangeTaskStatus, CreateTask, ListTasks
from portal.domain.entities import TaskStatus
from tests.fakes import FixedClock, InMemoryTaskRepository


def test_empty_repository_returns_zero_summary():
    tasks = InMemoryTaskRepository()
    clock = FixedClock(datetime(2026, 11, 26, 9))
    result = ListTasks(tasks, clock).execute(1)
    assert result.tasks == []
    assert result.summary.total == 0
    assert result.summary.todo == result.summary.in_progress == result.summary.done == 0
    assert result.summary.overdue == 0


def test_summary_keeps_all_states_when_list_is_filtered():
    tasks = InMemoryTaskRepository()
    clock = FixedClock(datetime(2026, 11, 26, 9))
    create = CreateTask(tasks, clock)
    for title in ("Pendente QA", "Em andamento QA", "Concluída QA"):
        create.execute(1, TaskInput(title, "", "medium", None))
    # Seleciona pelo título, sem depender da ordem retornada pelo repositório.
    by_title = {task.title: task for task in tasks.list_by_owner(1)}
    change = ChangeTaskStatus(tasks, clock)
    change.execute(1, by_title["Em andamento QA"].id, "in_progress")
    completed = by_title["Concluída QA"]
    change.execute(1, completed.id, "in_progress")
    change.execute(1, completed.id, "done")

    filtered = ListTasks(tasks, clock).execute(1, TaskFilter(status=TaskStatus.DONE))
    assert [task.id for task in filtered.tasks] == [completed.id]
    assert filtered.summary.total == 3
    assert filtered.summary.todo == filtered.summary.in_progress == filtered.summary.done == 1
    assert filtered.summary.overdue == 0
