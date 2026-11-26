"""Sobe o portal de verdade (uvicorn em thread) para os testes Playwright."""

import os
import re
import socket
import threading
import time
import uuid
from pathlib import Path

import pytest
import uvicorn

from portal.config import Settings
from portal.presentation.app import create_app
from tests.e2e.pages.login_page import LoginPage, RegisterPage
from tests.e2e.pages.tasks_page import TaskFormPage, TasksPage

PASSWORD = "senha123"

# Quando definida (ex.: EVIDENCIAS_DIR=evidencias), cada cenário E2E salva capturas de tela.
EVIDENCE_DIR = os.getenv("EVIDENCIAS_DIR")


def _slug(text: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_-]+", "-", text).strip("-").lower()


class Evidence:
    """Salva capturas numeradas por cenário em <EVIDENCIAS_DIR>/e2e/<cenario>/."""

    def __init__(self, page, scenario: str) -> None:
        self._page = page
        self._step = 0
        self.folder = Path(EVIDENCE_DIR, "e2e", _slug(scenario)) if EVIDENCE_DIR else None

    def capture(self, step_name: str) -> None:
        if self.folder is None:
            return
        self._step += 1
        self.folder.mkdir(parents=True, exist_ok=True)
        path = self.folder / f"{self._step:02d}-{_slug(step_name)}.png"
        self._page.screenshot(path=str(path), full_page=True)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)


@pytest.fixture
def evidence(page, request) -> Evidence:
    return Evidence(page, request.node.name)


@pytest.fixture(autouse=True)
def final_evidence(evidence, request):
    """Captura o estado final de todo cenário, aprovado ou não."""
    yield
    report = getattr(request.node, "rep_call", None)
    result = "aprovado" if report is not None and report.passed else "falhou"
    evidence.capture(f"final-{result}")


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
