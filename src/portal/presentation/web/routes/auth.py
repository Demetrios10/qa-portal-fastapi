"""Páginas de cadastro, login e logout."""

from typing import Annotated

from fastapi import APIRouter, Form, Request, status
from fastapi.responses import RedirectResponse, Response

from portal.application.dtos import RegisterUserInput
from portal.domain.exceptions import (
    EmailAlreadyRegisteredError,
    InvalidCredentialsError,
    ValidationError,
)
from portal.presentation.dependencies import SESSION_COOKIE, ContainerDep
from portal.presentation.web.templating import render

router = APIRouter(tags=["web: auth"])

FormField = Annotated[str, Form()]


@router.get("/login")
def login_page(request: Request) -> Response:
    return render(request, "auth/login.html", {"form": {}, "error": None})


@router.post("/login")
def login(
    request: Request,
    container: ContainerDep,
    email: FormField = "",
    password: FormField = "",
) -> Response:
    try:
        user = container.authenticate_user.execute(email, password)
    except InvalidCredentialsError as error:
        return render(
            request,
            "auth/login.html",
            {"form": {"email": email}, "error": str(error)},
            status_code=status.HTTP_401_UNAUTHORIZED,
        )

    response = RedirectResponse("/tasks", status_code=status.HTTP_303_SEE_OTHER)
    response.set_cookie(
        SESSION_COOKIE,
        container.token_signer.sign(user.id),
        httponly=True,
        samesite="lax",
    )
    return response


@router.get("/register")
def register_page(request: Request) -> Response:
    return render(request, "auth/register.html", {"form": {}, "errors": {}})


@router.post("/register")
def register(
    request: Request,
    container: ContainerDep,
    name: FormField = "",
    email: FormField = "",
    password: FormField = "",
    password_confirmation: FormField = "",
) -> Response:
    form = {"name": name, "email": email}
    errors: dict[str, str] = {}

    if password != password_confirmation:
        errors["password_confirmation"] = "As senhas não conferem."
    else:
        try:
            container.register_user.execute(RegisterUserInput(name, email, password))
        except ValidationError as error:
            errors = error.errors
        except EmailAlreadyRegisteredError as error:
            errors = {"email": str(error)}

    if errors:
        return render(
            request,
            "auth/register.html",
            {"form": form, "errors": errors},
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        )
    return RedirectResponse("/login?message=registered", status_code=status.HTTP_303_SEE_OTHER)


@router.post("/logout")
def logout() -> Response:
    response = RedirectResponse("/login?message=logged_out", status_code=status.HTTP_303_SEE_OTHER)
    response.delete_cookie(SESSION_COOKIE)
    return response
