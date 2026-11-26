import pytest


@pytest.fixture
def settings(tmp_path):
    """Configuração isolada: cada teste usa um banco SQLite novo."""
    from portal.config import Settings

    return Settings(database_path=str(tmp_path / "portal.db"), secret_key="test-secret")


@pytest.fixture(autouse=True)
def _descricao_no_relatorio(request, record_property):
    """Leva a docstring do teste para o XML (JUnit), usado no relatório de evidências."""
    doc = getattr(request.function, "__doc__", None)
    if doc:
        record_property("descricao", doc.strip().splitlines()[0])
