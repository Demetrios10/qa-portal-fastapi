"""Composition root: o único lugar que conhece todas as implementações concretas."""

from dataclasses import dataclass

from portal.application.ports import Clock
from portal.application.use_cases.auth import AuthenticateUser, GetUser, RegisterUser
from portal.application.use_cases.tasks import (
    ChangeTaskStatus,
    CreateTask,
    DeleteTask,
    GetTask,
    ListTasks,
    UpdateTask,
)
from portal.config import Settings
from portal.infrastructure.clock import SystemClock
from portal.infrastructure.persistence.database import SQLiteDatabase
from portal.infrastructure.persistence.repositories import (
    SQLiteTaskRepository,
    SQLiteUserRepository,
)
from portal.infrastructure.security.password_hasher import Pbkdf2PasswordHasher
from portal.infrastructure.security.token_signer import TokenSigner


@dataclass(frozen=True)
class Container:
    register_user: RegisterUser
    authenticate_user: AuthenticateUser
    get_user: GetUser
    create_task: CreateTask
    get_task: GetTask
    update_task: UpdateTask
    change_task_status: ChangeTaskStatus
    delete_task: DeleteTask
    list_tasks: ListTasks
    token_signer: TokenSigner
    clock: Clock


def build_container(settings: Settings) -> Container:
    database = SQLiteDatabase(settings.database_path)
    database.create_schema()

    users = SQLiteUserRepository(database)
    tasks = SQLiteTaskRepository(database)
    hasher = Pbkdf2PasswordHasher()
    clock = SystemClock()

    return Container(
        register_user=RegisterUser(users, hasher),
        authenticate_user=AuthenticateUser(users, hasher),
        get_user=GetUser(users),
        create_task=CreateTask(tasks, clock),
        get_task=GetTask(tasks, clock),
        update_task=UpdateTask(tasks, clock),
        change_task_status=ChangeTaskStatus(tasks, clock),
        delete_task=DeleteTask(tasks, clock),
        list_tasks=ListTasks(tasks, clock),
        token_signer=TokenSigner(settings.secret_key, settings.session_max_age_seconds),
        clock=clock,
    )
