"""Tokens assinados com HMAC, usados no cookie de sessão e no Bearer da API."""

import base64
import hashlib
import hmac
import time
from collections.abc import Callable


class TokenSigner:
    def __init__(
        self,
        secret_key: str,
        max_age_seconds: int,
        time_source: Callable[[], float] = time.time,
    ) -> None:
        self._key = secret_key.encode()
        self._max_age = max_age_seconds
        self._time = time_source

    def sign(self, user_id: int) -> str:
        payload = f"{user_id}:{int(self._time())}"
        encoded = base64.urlsafe_b64encode(payload.encode()).decode().rstrip("=")
        return f"{encoded}.{self._signature(encoded)}"

    def verify(self, token: str) -> int | None:
        """Retorna o id do usuário ou None se o token for inválido ou expirado."""
        encoded, _, signature = token.partition(".")
        if not signature or not hmac.compare_digest(signature, self._signature(encoded)):
            return None
        try:
            padded = encoded + "=" * (-len(encoded) % 4)
            user_id, issued_at = base64.urlsafe_b64decode(padded).decode().split(":")
            if self._time() - int(issued_at) > self._max_age:
                return None
            return int(user_id)
        except ValueError:
            return None

    def _signature(self, encoded: str) -> str:
        return hmac.new(self._key, encoded.encode(), hashlib.sha256).hexdigest()
