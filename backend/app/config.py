from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# backend/app/config.py -> racine du dépôt
_REPO_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Configuration lue depuis les variables d'environnement (12-factor)."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    courses_dir: Path = _REPO_ROOT / "courses"
    database_url: str = "postgresql+psycopg://pipeline:pipeline@localhost:5432/pipeline"
    cors_origins: list[str] = ["http://localhost:3000"]

    # Comptes : OAuth GitHub (https://github.com/settings/developers)
    github_client_id: str = ""
    github_client_secret: str = ""
    # Connexion sans GitHub, pour le développement local UNIQUEMENT
    auth_dev_login: bool = False
    session_days: int = 30
    quiz_attempts_per_day: int = 3
    exam_attempts_per_day: int = 2

    # Observabilité : logs JSON (production) ou texte (lisible en dev)
    log_format: str = "json"
    # Logins GitHub autorisés à lire les avis des élèves, séparés par des virgules
    admin_logins: str = ""

    # Backoffice : les modifications de contenu deviennent des pull requests.
    # Jeton GitHub « fine-grained » limité au dépôt : Contents et Pull requests en écriture.
    github_content_token: str = ""
    github_content_repo: str = "Coulibaly0586/pipeline"
    github_content_base: str = "main"
    github_content_prefix: str = "courses"  # dossier des cours dans le dépôt

    def is_admin(self, login: str) -> bool:
        return login.lower() in {name.strip().lower() for name in self.admin_logins.split(",") if name.strip()}


@lru_cache
def get_settings() -> Settings:
    return Settings()
