"""Configuração do Jinja2 e textos exibidos na interface."""

from datetime import date
from pathlib import Path
from typing import Any

from fastapi import Request
from fastapi.templating import Jinja2Templates
from starlette.responses import Response

from portal.domain.entities import Priority, TaskStatus

TEMPLATES_DIR = Path(__file__).parent / "templates"
STATIC_DIR = Path(__file__).parent / "static"

STATUS_LABELS = {
    TaskStatus.TODO: "Pendente",
    TaskStatus.IN_PROGRESS: "Em andamento",
    TaskStatus.DONE: "Concluída",
}
PRIORITY_LABELS = {
    Priority.LOW: "Baixa",
    Priority.MEDIUM: "Média",
    Priority.HIGH: "Alta",
}
TRANSITION_LABELS = {
    TaskStatus.TODO: "Voltar para pendente",
    TaskStatus.IN_PROGRESS: "Iniciar",
    TaskStatus.DONE: "Concluir",
}
FLASH_MESSAGES = {
    "registered": "Conta criada! Faça login para continuar.",
    "logged_out": "Você saiu do portal.",
    "created": "Tarefa criada com sucesso.",
    "updated": "Tarefa atualizada com sucesso.",
    "deleted": "Tarefa excluída.",
    "status_changed": "Status atualizado.",
}

FLASH_ERRORS = {
    "invalid_transition": "Transição de status não permitida.",
}

templates = Jinja2Templates(directory=str(TEMPLATES_DIR))
templates.env.globals.update(
    status_labels=STATUS_LABELS,
    priority_labels=PRIORITY_LABELS,
    transition_labels=TRANSITION_LABELS,
    statuses=list(TaskStatus),
    priorities=list(Priority),
)


def render(
    request: Request,
    template: str,
    context: dict[str, Any] | None = None,
    status_code: int = 200,
) -> Response:
    context = {"today": date.today(), **(context or {})}
    message_key = request.query_params.get("message", "")
    context.setdefault("flash", FLASH_MESSAGES.get(message_key))
    context.setdefault("flash_error", FLASH_ERRORS.get(request.query_params.get("error", "")))
    return templates.TemplateResponse(request, template, context, status_code=status_code)
