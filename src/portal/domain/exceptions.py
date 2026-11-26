"""Exceções de domínio: expressam violações de regras de negócio."""


class DomainError(Exception):
    """Base para todos os erros de negócio."""


class ValidationError(DomainError):
    """Um ou mais campos não respeitam as regras de negócio.

    `errors` mapeia o nome do campo para a mensagem exibida ao usuário.
    """

    def __init__(self, errors: dict[str, str]) -> None:
        super().__init__("; ".join(f"{field}: {msg}" for field, msg in errors.items()))
        self.errors = errors


class InvalidStatusTransitionError(DomainError):
    def __init__(self, current: str, requested: str) -> None:
        super().__init__(f"Não é possível mudar o status de '{current}' para '{requested}'.")
        self.current = current
        self.requested = requested


class TaskNotFoundError(DomainError):
    def __init__(self, task_id: int) -> None:
        super().__init__(f"Tarefa {task_id} não encontrada.")
        self.task_id = task_id


class EmailAlreadyRegisteredError(DomainError):
    def __init__(self, email: str) -> None:
        super().__init__(f"O e-mail {email} já está cadastrado.")
        self.email = email


class InvalidCredentialsError(DomainError):
    def __init__(self) -> None:
        super().__init__("E-mail ou senha inválidos.")
