import os
import uuid
import tempfile
from collections.abc import Iterator
from pathlib import Path

import pytest

# Base SQLite jetable pour les tests : définie AVANT l'import de l'application.
_db_file = Path(tempfile.mkdtemp()) / "test.db"
os.environ["DATABASE_URL"] = f"sqlite:///{_db_file.as_posix()}"
os.environ["AUTH_DEV_LOGIN"] = "true"
os.environ["GITHUB_CLIENT_ID"] = ""
os.environ["GITHUB_CLIENT_SECRET"] = ""

from alembic import command  # noqa: E402
from alembic.config import Config  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402

BACKEND_DIR = Path(__file__).resolve().parents[1]


def alembic_config(url: str) -> Config:
    config = Config(str(BACKEND_DIR / "alembic.ini"))
    config.attributes["skip_logging"] = True
    config.set_main_option("sqlalchemy.url", url)
    return config


# La base de test est construite par les migrations, exactement comme en production
command.upgrade(alembic_config(os.environ["DATABASE_URL"]), "head")


@pytest.fixture(scope="session")
def client() -> Iterator[TestClient]:
    # Le "with" déclenche le lifespan : chargement des cours.
    with TestClient(app) as test_client:
        yield test_client


def login(client: TestClient, name: str | None = None) -> dict[str, str]:
    """Crée (ou reconnecte) un élève de développement et renvoie l'en-tête d'auth."""
    response = client.post("/api/auth/dev", json={"login": name or f"eleve-{uuid.uuid4().hex[:8]}"})
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['token']}"}


@pytest.fixture
def auth(client: TestClient) -> dict[str, str]:
    """Un nouvel élève par test : les limites de tentatives ne se mélangent pas."""
    return login(client)
