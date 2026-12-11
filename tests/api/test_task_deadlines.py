"""Verifica a mesma regra de prazo na API, no resumo e na página HTML."""

from datetime import datetime, timedelta

from fastapi.testclient import TestClient

from portal.presentation.app import create_app
from tests.fakes import FixedClock


def test_overdue_status_uses_the_same_clock_in_api_and_web(settings, monkeypatch):
    """Uma tarefa em dia fica atrasada no dia seguinte em todas as superfícies."""
    clock = FixedClock(datetime(2040, 3, 10, 12))
    monkeypatch.setattr("portal.container.SystemClock", lambda: clock)
    credentials = {"email": "ana@example.com", "password": "senha123"}
    with TestClient(create_app(settings)) as client:
        registered = client.post("/api/auth/register", json={"name": "Ana", **credentials})
        assert registered.status_code == 201
        token = client.post("/api/auth/token", json=credentials).json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        assert client.post("/login", data=credentials).status_code == 200

        created = client.post(
            "/api/tasks",
            headers=headers,
            json={"title": "Revisar prazos", "due_date": clock.now().date().isoformat()},
        )
        assert created.status_code == 201
        assert created.json()["overdue"] is False
        assert "vence hoje" in client.get("/tasks").text

        clock.current += timedelta(days=1)
        task_id = created.json()["id"]
        listed = client.get("/api/tasks", headers=headers, params={"overdue": "true"}).json()
        assert listed["summary"]["overdue"] == 1
        assert [(item["id"], item["overdue"]) for item in listed["items"]] == [(task_id, True)]
        assert client.get(f"/api/tasks/{task_id}", headers=headers).json()["overdue"] is True
        assert "atrasada há 1 dia" in client.get("/tasks?overdue=true").text
