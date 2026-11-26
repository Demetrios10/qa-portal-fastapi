"""Fábrica da aplicação FastAPI."""

from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from portal.config import Settings
from portal.container import build_container
from portal.presentation.api import routes as api_routes
from portal.presentation.errors import register_exception_handlers
from portal.presentation.web.routes import auth as auth_pages
from portal.presentation.web.routes import tasks as task_pages
from portal.presentation.web.templating import STATIC_DIR


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings.from_env()

    app = FastAPI(
        title="QA Portal",
        description="Portal de tarefas para praticar testes funcionais, de API e E2E.",
        version="1.0.0",
    )
    app.state.container = build_container(settings)

    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
    app.include_router(auth_pages.router)
    app.include_router(task_pages.router)
    app.include_router(api_routes.router)
    register_exception_handlers(app)

    @app.get("/", include_in_schema=False)
    def home() -> RedirectResponse:
        return RedirectResponse("/tasks")

    @app.get("/health", tags=["infra"])
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app
