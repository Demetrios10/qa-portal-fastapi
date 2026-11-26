"""Tradução de exceções de domínio para respostas HTTP."""

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse, RedirectResponse, Response

from portal.domain.exceptions import (
    DomainError,
    EmailAlreadyRegisteredError,
    InvalidCredentialsError,
    InvalidStatusTransitionError,
    TaskNotFoundError,
    ValidationError,
)
from portal.presentation.dependencies import SESSION_COOKIE, LoginRequiredError
from portal.presentation.web.templating import render

_STATUS_BY_ERROR: dict[type[DomainError], int] = {
    ValidationError: status.HTTP_422_UNPROCESSABLE_ENTITY,
    TaskNotFoundError: status.HTTP_404_NOT_FOUND,
    InvalidStatusTransitionError: status.HTTP_409_CONFLICT,
    EmailAlreadyRegisteredError: status.HTTP_409_CONFLICT,
    InvalidCredentialsError: status.HTTP_401_UNAUTHORIZED,
}


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(LoginRequiredError, _handle_login_required)
    app.add_exception_handler(DomainError, _handle_domain_error)


def _handle_login_required(request: Request, exc: Exception) -> Response:
    response = RedirectResponse("/login", status_code=status.HTTP_303_SEE_OTHER)
    response.delete_cookie(SESSION_COOKIE)
    return response


def _handle_domain_error(request: Request, exc: Exception) -> Response:
    assert isinstance(exc, DomainError)
    status_code = _STATUS_BY_ERROR.get(type(exc), status.HTTP_400_BAD_REQUEST)

    if request.url.path.startswith("/api"):
        body: dict = {"detail": str(exc)}
        if isinstance(exc, ValidationError):
            body["errors"] = exc.errors
        return JSONResponse(body, status_code=status_code)

    return render(request, "error.html", {"message": str(exc)}, status_code=status_code)
