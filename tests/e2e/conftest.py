"""Sobe o portal de verdade (uvicorn em thread) para os testes Playwright."""

import socket
import threading
import time
import uuid

import pytest
import uvicorn

from portal.config import Settings
from portal.presentation.app import create_app
from tests.e2e.pages.login_page import LoginPage, RegisterPage
from tests.e2e.pages.tasks_page import TaskFormPage, TasksPage

PASSWORD = "senha123"


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


@pytest.fixture(scope="session")
def live_server(tmp_path_factory):
    db_path = tmp_path_factory.mktemp("e2e") / "portal.db"
    app = create_app(Settings(database_path=str(db_path), secret_key="e2e-secret"))
    port = _free_port()
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning"))

    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    deadline = time.time() + 10
    while not server.started:
        if time.time() > deadline:
            raise RuntimeError("Servidor não subiu a tempo.")
        time.sleep(0.05)

    yield f"http://127.0.0.1:{port}"
    server.should_exit = True
    thread.join(timeout=5)


@pytest.fixture
def new_user(page, live_server):
    """Cria um usuário único por teste (isolamento de massa de dados)."""
    email = f"qa-{uuid.uuid4().hex[:8]}@example.com"
    RegisterPage(page, live_server).open().register("Ana QA", email, PASSWORD)
    return {"email": email, "password": PASSWORD, "name": "Ana QA"}


@pytest.fixture
def logged_in(page, live_server, new_user):
    LoginPage(page, live_server).open().login(new_user["email"], new_user["password"])
    return new_user


@pytest.fixture
def tasks_page(page, live_server) -> TasksPage:
    return TasksPage(page, live_server)


@pytest.fixture
def task_form(page) -> TaskFormPage:
    return TaskFormPage(page)
