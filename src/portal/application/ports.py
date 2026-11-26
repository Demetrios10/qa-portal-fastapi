"""Portas de serviços externos usadas pelos casos de uso."""

from abc import ABC, abstractmethod
from datetime import datetime


class PasswordHasher(ABC):
    @abstractmethod
    def hash(self, password: str) -> str: ...

    @abstractmethod
    def verify(self, password: str, password_hash: str) -> bool: ...


class Clock(ABC):
    @abstractmethod
    def now(self) -> datetime: ...
