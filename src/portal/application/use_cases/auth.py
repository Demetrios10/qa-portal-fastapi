"""Casos de uso de cadastro e autenticação."""

from portal.application.dtos import RegisterUserInput
from portal.application.ports import PasswordHasher
from portal.domain.entities import User
from portal.domain.exceptions import EmailAlreadyRegisteredError, InvalidCredentialsError
from portal.domain.repositories import UserRepository


class RegisterUser:
    def __init__(self, users: UserRepository, hasher: PasswordHasher) -> None:
        self._users = users
        self._hasher = hasher

    def execute(self, data: RegisterUserInput) -> User:
        User.validate_registration(data.name, data.email, data.password)
        email = User.normalize_email(data.email)

        if self._users.get_by_email(email) is not None:
            raise EmailAlreadyRegisteredError(email)

        user = User(
            name=data.name.strip(),
            email=email,
            password_hash=self._hasher.hash(data.password),
        )
        return self._users.add(user)


class AuthenticateUser:
    def __init__(self, users: UserRepository, hasher: PasswordHasher) -> None:
        self._users = users
        self._hasher = hasher

    def execute(self, email: str, password: str) -> User:
        user = self._users.get_by_email(User.normalize_email(email))
        # Mesma mensagem para e-mail inexistente e senha errada: não revela quem tem conta.
        if user is None or not self._hasher.verify(password, user.password_hash):
            raise InvalidCredentialsError()
        return user


class GetUser:
    def __init__(self, users: UserRepository) -> None:
        self._users = users

    def execute(self, user_id: int) -> User | None:
        return self._users.get_by_id(user_id)
