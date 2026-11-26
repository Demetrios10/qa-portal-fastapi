import pytest


@pytest.fixture
def settings(tmp_path):
    """Configuração isolada: cada teste usa um banco SQLite novo."""
    from portal.config import Settings

    return Settings(database_path=str(tmp_path / "portal.db"), secret_key="test-secret")
