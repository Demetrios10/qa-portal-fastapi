from datetime import date, datetime

import pytest

from portal.domain.entities import Priority, Task, TaskStatus
from portal.domain.exceptions import InvalidStatusTransitionError, ValidationError

NOW = datetime(2026, 11, 26, 10, 0)
TODAY = NOW.date()


def make_task(**overrides) -> Task:
    data = dict(
        owner_id=1,
        title="Validar fluxo de login",
        description="",
        priority=Priority.MEDIUM,
        due_date=None,
        now=NOW,
    )
    data.update(overrides)
    return Task.create(**data)


class TestTaskCreation:
    def test_new_task_starts_as_todo_and_trims_text(self):
        task = make_task(title="  Revisar casos  ", description="  detalhes ")

        assert task.status is TaskStatus.TODO
        assert task.title == "Revisar casos"
        assert task.description == "detalhes"

    @pytest.mark.parametrize("title", ["", "ab", "   ab   ", "x" * 101])
    def test_rejects_title_outside_limits(self, title):
        with pytest.raises(ValidationError) as error:
            make_task(title=title)
        assert "title" in error.value.errors

    @pytest.mark.parametrize("title", ["abc", "x" * 100])
    def test_accepts_title_on_boundaries(self, title):
        assert make_task(title=title).title == title

    def test_rejects_description_longer_than_500(self):
        with pytest.raises(ValidationError) as error:
            make_task(description="x" * 501)
        assert "description" in error.value.errors

    def test_rejects_due_date_in_the_past(self):
        with pytest.raises(ValidationError) as error:
            make_task(due_date=date(2026, 11, 25))
        assert "due_date" in error.value.errors

    def test_accepts_due_date_today(self):
        assert make_task(due_date=TODAY).due_date == TODAY

    def test_reports_all_invalid_fields_at_once(self):
        with pytest.raises(ValidationError) as error:
            make_task(title="", description="x" * 501, due_date=date(2020, 1, 1))
        assert set(error.value.errors) == {"title", "description", "due_date"}


class TestTaskEdition:
    def test_keeps_existing_past_due_date_when_unchanged(self):
        task = make_task(due_date=TODAY)
        later = datetime(2026, 12, 10)

        task.edit(
            title="Novo título", description="", priority=Priority.HIGH, due_date=TODAY, now=later
        )

        assert task.title == "Novo título"
        assert task.updated_at == later

    def test_rejects_changing_due_date_to_the_past(self):
        task = make_task()
        with pytest.raises(ValidationError):
            task.edit(
                title="Título",
                description="",
                priority=Priority.LOW,
                due_date=date(2026, 1, 1),
                now=NOW,
            )


class TestTaskStatusFlow:
    @pytest.mark.parametrize(
        ("path", "expected"),
        [
            ([TaskStatus.IN_PROGRESS], TaskStatus.IN_PROGRESS),
            ([TaskStatus.IN_PROGRESS, TaskStatus.DONE], TaskStatus.DONE),
            ([TaskStatus.IN_PROGRESS, TaskStatus.TODO], TaskStatus.TODO),
            ([TaskStatus.IN_PROGRESS, TaskStatus.DONE, TaskStatus.TODO], TaskStatus.TODO),
        ],
    )
    def test_allowed_transitions(self, path, expected):
        task = make_task()
        for status in path:
            task.change_status(status, now=NOW)
        assert task.status is expected

    @pytest.mark.parametrize("invalid", [TaskStatus.DONE, TaskStatus.TODO])
    def test_todo_cannot_jump_to_done_or_stay_todo(self, invalid):
        with pytest.raises(InvalidStatusTransitionError):
            make_task().change_status(invalid, now=NOW)


class TestOverdue:
    def test_is_overdue_when_due_date_passed_and_not_done(self):
        task = make_task(due_date=TODAY)
        assert task.is_overdue(date(2026, 11, 27))

    def test_done_task_is_never_overdue(self):
        task = make_task(due_date=TODAY)
        task.change_status(TaskStatus.IN_PROGRESS, now=NOW)
        task.change_status(TaskStatus.DONE, now=NOW)
        assert not task.is_overdue(date(2027, 1, 1))

    def test_task_without_due_date_is_never_overdue(self):
        assert not make_task().is_overdue(date(2030, 1, 1))
