"""Testes de API com o TestClient do FastAPI (sem subir servidor)."""

from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

from portal.presentation.app import create_app

PASSWORD = "senha123"


@pytest.fixture
def client(settings):
    return TestClient(create_app(settings))


def register_and_login(client, email="ana@example.com") -> dict[str, str]:
    client.post("/api/auth/register", json={"name": "Ana", "email": email, "password": PASSWORD})
    token = client.post("/api/auth/token", json={"email": email, "password": PASSWORD})
    return {"Authorization": f"Bearer {token.json()['access_token']}"}


@pytest.fixture
def auth(client):
    return register_and_login(client)


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


class TestAuthApi:
    def test_register_returns_201_without_password(self, client):
        response = client.post(
            "/api/auth/register",
            json={"name": "Ana", "email": "ANA@example.com", "password": PASSWORD},
        )
        assert response.status_code == 201
        assert response.json() == {"id": 1, "name": "Ana", "email": "ana@example.com"}

    def test_duplicated_email_returns_409(self, client, auth):
        response = client.post(
            "/api/auth/register",
            json={"name": "Ana", "email": "ana@example.com", "password": PASSWORD},
        )
        assert response.status_code == 409

    def test_weak_password_returns_422_with_field_errors(self, client):
        response = client.post(
            "/api/auth/register", json={"name": "Ana", "email": "a@b.com", "password": "123"}
        )
        assert response.status_code == 422
        assert "password" in response.json()["errors"]

    def test_wrong_password_returns_401(self, client, auth):
        response = client.post(
            "/api/auth/token", json={"email": "ana@example.com", "password": "errada123"}
        )
        assert response.status_code == 401

    @pytest.mark.parametrize("header", [None, "Bearer invalido", "Basic abc"])
    def test_protected_endpoint_requires_valid_token(self, client, header):
        headers = {"Authorization": header} if header else {}
        assert client.get("/api/tasks", headers=headers).status_code == 401


class TestTasksApi:
    def test_full_task_lifecycle(self, client, auth):
        created = client.post(
            "/api/tasks", headers=auth, json={"title": "Regressivo", "priority": "high"}
        )
        assert created.status_code == 201
        task = created.json()
        assert task["status"] == "todo"
        assert task["allowed_transitions"] == ["in_progress"]

        url = f"/api/tasks/{task['id']}"
        updated = client.put(url, headers=auth, json={"title": "Regressivo v2", "priority": "low"})
        assert updated.json()["title"] == "Regressivo v2"

        started = client.patch(f"{url}/status", headers=auth, json={"status": "in_progress"})
        assert started.json()["status"] == "in_progress"

        assert client.delete(url, headers=auth).status_code == 204
        assert client.get(url, headers=auth).status_code == 404

    def test_invalid_transition_returns_409(self, client, auth):
        task = client.post("/api/tasks", headers=auth, json={"title": "Pular etapa"}).json()
        response = client.patch(
            f"/api/tasks/{task['id']}/status", headers=auth, json={"status": "done"}
        )
        assert response.status_code == 409

    def test_past_due_date_returns_422(self, client, auth):
        yesterday = (date.today() - timedelta(days=1)).isoformat()
        response = client.post(
            "/api/tasks", headers=auth, json={"title": "Atrasada", "due_date": yesterday}
        )
        assert response.status_code == 422
        assert "due_date" in response.json()["errors"]

    def test_filters_and_summary(self, client, auth):
        for title in ("API de sinistros", "Tela de login"):
            client.post("/api/tasks", headers=auth, json={"title": title})

        body = client.get("/api/tasks", headers=auth, params={"q": "sinistro"}).json()
        assert [t["title"] for t in body["items"]] == ["API de sinistros"]
        assert body["summary"]["total"] == 2

        overdue = client.get("/api/tasks", headers=auth, params={"overdue": "true"}).json()
        assert overdue["items"] == []

        assert client.get("/api/tasks", headers=auth, params={"status": "xyz"}).status_code == 422

    def test_user_cannot_see_tasks_of_another_user(self, client, auth):
        task = client.post("/api/tasks", headers=auth, json={"title": "Privada"}).json()
        intruder = register_and_login(client, email="bob@example.com")

        assert client.get(f"/api/tasks/{task['id']}", headers=intruder).status_code == 404
        assert client.get("/api/tasks", headers=intruder).json()["items"] == []
