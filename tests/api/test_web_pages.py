"""Testes das páginas HTML (fluxos de formulário) com o TestClient."""

import pytest
from fastapi.testclient import TestClient

from portal.presentation.app import create_app


@pytest.fixture
def client(settings):
    return TestClient(create_app(settings))


@pytest.fixture
def logged_client(client):
    client.post(
        "/register",
        data={
            "name": "Ana",
            "email": "ana@example.com",
            "password": "senha123",
            "password_confirmation": "senha123",
        },
    )
    client.post("/login", data={"email": "ana@example.com", "password": "senha123"})
    return client


def test_tasks_page_redirects_anonymous_user_to_login(client):
    response = client.get("/tasks", follow_redirects=False)
    assert response.status_code == 303
    assert response.headers["location"] == "/login"


def test_register_shows_error_when_passwords_differ(client):
    response = client.post(
        "/register",
        data={
            "name": "Ana",
            "email": "ana@example.com",
            "password": "senha123",
            "password_confirmation": "outra123",
        },
    )
    assert response.status_code == 422
    assert 'data-testid="error-password_confirmation"' in response.text


def test_login_with_wrong_password_shows_error(client):
    response = client.post("/login", data={"email": "x@example.com", "password": "errada123"})
    assert response.status_code == 401
    assert 'data-testid="login-error"' in response.text


def test_create_task_and_see_it_in_list(logged_client):
    response = logged_client.post("/tasks", data={"title": "Teste E2E", "priority": "high"})
    assert response.status_code == 200  # após seguir o redirect
    assert "Tarefa criada com sucesso." in response.text
    assert "Teste E2E" in response.text


def test_create_task_with_invalid_title_keeps_form_values(logged_client):
    response = logged_client.post("/tasks", data={"title": "ab", "description": "manter"})
    assert response.status_code == 422
    assert 'data-testid="error-title"' in response.text
    assert "manter" in response.text


@pytest.mark.parametrize("editing", [False, True], ids=["criacao", "edicao"])
def test_invalid_due_date_keeps_form_values_without_saving(logged_client, editing):
    url = "/tasks"
    if editing:
        created = logged_client.post("/tasks", data={"title": "Tarefa existente"})
        assert created.status_code == 200
        url = "/tasks/1/edit"

    response = logged_client.post(
        url,
        data={
            "title": "Alteração não salva",
            "description": "Preserve esta descrição",
            "priority": "high",
            "due_date": "31/02/2027",
        },
    )

    assert response.status_code == 422
    assert 'data-testid="error-due_date"' in response.text
    assert "Preserve esta descrição" in response.text
    assert "31/02/2027" in response.text
    assert 'value="high" selected' in response.text
    listing = logged_client.get("/tasks")
    assert "Alteração não salva" not in listing.text
    if editing:
        assert "Tarefa existente" in listing.text


def test_invalid_transition_shows_flash_error(logged_client):
    logged_client.post("/tasks", data={"title": "Fluxo"})
    response = logged_client.post("/tasks/1/status", data={"new_status": "done"})
    assert 'data-testid="flash-error"' in response.text


def test_overdue_shortcut_shows_empty_state_when_nothing_is_late(logged_client):
    logged_client.post("/tasks", data={"title": "No prazo"})
    response = logged_client.get("/tasks?overdue=true")
    assert 'data-testid="empty-state"' in response.text
    assert 'data-testid="summary-link-overdue"' in response.text


def test_edit_page_of_missing_task_returns_404(logged_client):
    assert logged_client.get("/tasks/999/edit").status_code == 404


def test_logout_clears_session(logged_client):
    logged_client.post("/logout")
    assert logged_client.get("/tasks", follow_redirects=False).status_code == 303
