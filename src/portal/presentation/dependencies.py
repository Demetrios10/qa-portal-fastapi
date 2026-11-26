"""Dependências do FastAPI compartilhadas entre as rotas web e a API."""

from typing import Annotated

from fastapi import Depends, Header, HTTPException, Request, status

from portal.container import Container
from portal.domain.entities import User

SESSION_COOKIE = "portal_session"


class LoginRequiredError(Exception):
    """Sessão web ausente ou inválida: o handler redireciona para /login."""


def get_container(request: Request) -> Container:
    return request.app.state.container


ContainerDep = Annotated[Container, Depends(get_container)]


def get_current_user(request: Request, container: ContainerDep) -> User:
    token = request.cookies.get(SESSION_COOKIE)
    user = _resolve_user(container, token)
    if user is None:
        raise LoginRequiredError()
    return user


def get_api_user(
    container: ContainerDep,
    authorization: Annotated[str | None, Header()] = None,
) -> User:
    scheme, _, token = (authorization or "").partition(" ")
    user = _resolve_user(container, token) if scheme.lower() == "bearer" else None
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token ausente, inválido ou expirado.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


def _resolve_user(container: Container, token: str | None) -> User | None:
    user_id = container.token_signer.verify(token) if token else None
    return container.get_user.execute(user_id) if user_id is not None else None


CurrentUser = Annotated[User, Depends(get_current_user)]
ApiUser = Annotated[User, Depends(get_api_user)]
