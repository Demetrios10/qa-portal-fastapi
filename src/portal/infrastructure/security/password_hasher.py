"""Hash de senha com PBKDF2-SHA256 (biblioteca padrão, sem dependências)."""

import hashlib
import hmac
import secrets

from portal.application.ports import PasswordHasher

_ALGORITHM = "pbkdf2_sha256"


class Pbkdf2PasswordHasher(PasswordHasher):
    def __init__(self, iterations: int = 310_000) -> None:
        self._iterations = iterations

    def hash(self, password: str) -> str:
        salt = secrets.token_hex(16)
        digest = self._digest(password, salt, self._iterations)
        return f"{_ALGORITHM}${self._iterations}${salt}${digest}"

    def verify(self, password: str, password_hash: str) -> bool:
        try:
            algorithm, iterations, salt, expected = password_hash.split("$")
        except ValueError:
            return False
        if algorithm != _ALGORITHM:
            return False
        actual = self._digest(password, salt, int(iterations))
        return hmac.compare_digest(actual, expected)

    @staticmethod
    def _digest(password: str, salt: str, iterations: int) -> str:
        return hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), iterations).hex()
