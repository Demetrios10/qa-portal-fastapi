"""Configuração lida de variáveis de ambiente."""

import os
from dataclasses import dataclass

_DEV_SECRET = "dev-secret-change-me"


@dataclass(frozen=True)
class Settings:
    database_path: str = "data/portal.db"
    secret_key: str = _DEV_SECRET
    session_max_age_seconds: int = 60 * 60 * 8

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            database_path=os.getenv("PORTAL_DATABASE_PATH", cls.database_path),
            secret_key=os.getenv("PORTAL_SECRET_KEY", _DEV_SECRET),
            session_max_age_seconds=int(
                os.getenv("PORTAL_SESSION_MAX_AGE", str(cls.session_max_age_seconds))
            ),
        )
