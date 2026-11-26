"""Portas de persistência (interfaces).

O domínio define O QUE precisa; a infraestrutura decide COMO guardar.
"""

from abc import ABC, abstractmethod

from portal.domain.entities import Task, User


class UserRepository(ABC):
    @abstractmethod
    def add(self, user: User) -> User: ...

    @abstractmethod
    def get_by_id(self, user_id: int) -> User | None: ...

    @abstractmethod
    def get_by_email(self, email: str) -> User | None: ...


class TaskRepository(ABC):
    @abstractmethod
    def add(self, task: Task) -> Task: ...

    @abstractmethod
    def update(self, task: Task) -> None: ...

    @abstractmethod
    def delete(self, task_id: int) -> None: ...

    @abstractmethod
    def get_by_id(self, task_id: int) -> Task | None: ...

    @abstractmethod
    def list_by_owner(self, owner_id: int) -> list[Task]:
        """Retorna as tarefas do usuário, da mais recente para a mais antiga."""
