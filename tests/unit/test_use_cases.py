from datetime import date, datetime

import pytest

from portal.application.dtos import RegisterUserInput, TaskFilter, TaskInput
from portal.application.use_cases.auth import AuthenticateUser, RegisterUser
from portal.application.use_cases.tasks import (
    ChangeTaskStatus,
    CreateTask,
    DeleteTask,
    GetTask,
    ListTasks,
    UpdateTask,
)
from portal.domain.entities import TaskStatus
from portal.domain.exceptions import (
    EmailAlreadyRegisteredError,
    InvalidCredentialsError,
    TaskNotFoundError,
    ValidationError,
)
from tests.fakes import FakeHasher, FixedClock, InMemoryTaskRepository, InMemoryUserRepository

OWNER, STRANGER = 1, 2


@pytest.fixture
def clock():
    return FixedClock(datetime(2026, 11, 26, 9, 0))


@pytest.fixture
def tasks():
    return InMemoryTaskRepository()


def task_input(title="Testar checkout", priority="medium", due_date=None):
    return TaskInput(title=title, description="", priority=priority, due_date=due_date)


class TestRegisterAndAuthenticate:
    @pytest.fixture
    def users(self):
        return InMemoryUserRepository()

    def test_registers_user_with_normalized_email_and_hashed_password(self, users):
        user = RegisterUser(users, FakeHasher()).execute(
            RegisterUserInput("Ana QA", "  Ana@Example.COM ", "senha123")
        )
        assert user.id == 1
        assert user.email == "ana@example.com"
        assert user.password_hash != "senha123"

    def test_rejects_duplicated_email_ignoring_case(self, users):
        register = RegisterUser(users, FakeHasher())
        register.execute(RegisterUserInput("Ana", "ana@example.com", "senha123"))

        with pytest.raises(EmailAlreadyRegisteredError):
            register.execute(RegisterUserInput("Outra", "ANA@example.com", "senha123"))

    @pytest.mark.parametrize("password", ["curta1", "somenteletras", "12345678"])
    def test_rejects_weak_password(self, users, password):
        with pytest.raises(ValidationError) as error:
            RegisterUser(users, FakeHasher()).execute(
                RegisterUserInput("Ana", "ana@example.com", password)
            )
        assert "password" in error.value.errors

    def test_authenticates_with_valid_credentials(self, users):
        RegisterUser(users, FakeHasher()).execute(
            RegisterUserInput("Ana", "ana@example.com", "senha123")
        )
        user = AuthenticateUser(users, FakeHasher()).execute("ANA@example.com", "senha123")
        assert user.name == "Ana"

    @pytest.mark.parametrize(
        ("email", "password"),
        [("ana@example.com", "errada123"), ("ninguem@example.com", "senha123")],
    )
    def test_rejects_invalid_credentials_with_same_error(self, users, email, password):
        RegisterUser(users, FakeHasher()).execute(
            RegisterUserInput("Ana", "ana@example.com", "senha123")
        )
        with pytest.raises(InvalidCredentialsError):
            AuthenticateUser(users, FakeHasher()).execute(email, password)


class TestTaskUseCases:
    def test_create_and_get_task(self, tasks, clock):
        created = CreateTask(tasks, clock).execute(OWNER, task_input())
        fetched = GetTask(tasks, clock).execute(OWNER, created.id)
        assert fetched.title == "Testar checkout"
        assert fetched.created_at == clock.now()

    def test_rejects_invalid_priority(self, tasks, clock):
        with pytest.raises(ValidationError) as error:
            CreateTask(tasks, clock).execute(OWNER, task_input(priority="urgent"))
        assert "priority" in error.value.errors

    def test_user_cannot_access_task_from_another_user(self, tasks, clock):
        created = CreateTask(tasks, clock).execute(OWNER, task_input())

        with pytest.raises(TaskNotFoundError):
            GetTask(tasks, clock).execute(STRANGER, created.id)
        with pytest.raises(TaskNotFoundError):
            DeleteTask(tasks, clock).execute(STRANGER, created.id)

    def test_update_task(self, tasks, clock):
        created = CreateTask(tasks, clock).execute(OWNER, task_input())
        UpdateTask(tasks, clock).execute(
            OWNER, created.id, task_input(title="Título editado", priority="high")
        )
        assert GetTask(tasks, clock).execute(OWNER, created.id).title == "Título editado"

    def test_change_status_persists(self, tasks, clock):
        created = CreateTask(tasks, clock).execute(OWNER, task_input())
        ChangeTaskStatus(tasks, clock).execute(OWNER, created.id, "in_progress")
        assert GetTask(tasks, clock).execute(OWNER, created.id).status is TaskStatus.IN_PROGRESS

    def test_delete_task(self, tasks, clock):
        created = CreateTask(tasks, clock).execute(OWNER, task_input())
        DeleteTask(tasks, clock).execute(OWNER, created.id)
        with pytest.raises(TaskNotFoundError):
            GetTask(tasks, clock).execute(OWNER, created.id)


class TestListTasks:
    @pytest.fixture
    def seeded(self, tasks, clock):
        create = CreateTask(tasks, clock)
        create.execute(OWNER, task_input("Regressivo de pagamentos", due_date=date(2026, 11, 26)))
        doing = create.execute(OWNER, task_input("Exploratório de sinistros"))
        create.execute(STRANGER, task_input("Tarefa de outra pessoa"))
        ChangeTaskStatus(tasks, clock).execute(OWNER, doing.id, "in_progress")
        return tasks

    def test_lists_only_owner_tasks_newest_first(self, seeded, clock):
        result = ListTasks(seeded, clock).execute(OWNER)
        assert [t.title for t in result.tasks] == [
            "Exploratório de sinistros",
            "Regressivo de pagamentos",
        ]

    def test_filters_by_status_and_search(self, seeded, clock):
        list_tasks = ListTasks(seeded, clock)
        by_status = list_tasks.execute(OWNER, TaskFilter(status=TaskStatus.IN_PROGRESS))
        by_search = list_tasks.execute(OWNER, TaskFilter(search="PAGAMENTOS"))

        assert [t.title for t in by_status.tasks] == ["Exploratório de sinistros"]
        assert [t.title for t in by_search.tasks] == ["Regressivo de pagamentos"]

    def test_filters_only_overdue_tasks(self, seeded, clock):
        clock.current = datetime(2026, 11, 28)
        result = ListTasks(seeded, clock).execute(OWNER, TaskFilter(overdue_only=True))
        assert [t.title for t in result.tasks] == ["Regressivo de pagamentos"]

    def test_summary_counts_all_owner_tasks_regardless_of_filter(self, seeded, clock):
        clock.current = datetime(2026, 11, 28)
        result = ListTasks(seeded, clock).execute(OWNER, TaskFilter(search="nada"))

        assert result.tasks == []
        assert (
            result.summary.total,
            result.summary.todo,
            result.summary.in_progress,
            result.summary.done,
            result.summary.overdue,
        ) == (2, 1, 1, 0, 1)
