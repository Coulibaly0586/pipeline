from functools import lru_cache
from pathlib import Path

from pydantic import field_validator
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
    # Toujours admin du backoffice, quoi que dise la base, séparés par des virgules :
    #  - ADMIN_GITHUB_IDS : identifiants numériques GitHub (recommandé : ils ne changent
    #    jamais, alors qu'un pseudo libéré par un renommage peut être repris par un autre) ;
    #  - ADMIN_LOGINS : pseudos, GitHub ou comptes de développement.
    admin_github_ids: str = ""
    admin_logins: str = ""

    # Backoffice : les modifications de contenu deviennent des pull requests.
    # Jeton GitHub « fine-grained » limité au dépôt : Contents et Pull requests en écriture.
    github_content_token: str = ""
    github_content_repo: str = "Coulibaly0586/pipeline"
    github_content_base: str = "main"
    github_content_prefix: str = "courses"  # dossier des cours dans le dépôt

    @field_validator("admin_github_ids")
    @classmethod
    def _numeric_ids(cls, value: str) -> str:
        # Une faute de frappe ne doit pas passer inaperçue : on refuse de démarrer
        if any(not part.strip().isdigit() for part in value.split(",") if part.strip()):
            raise ValueError("ADMIN_GITHUB_IDS : identifiants numériques GitHub, séparés par des virgules")
        return value

    def admin_by_id(self, github_id: int) -> bool:
        return github_id >= 0 and str(github_id) in {part.strip() for part in self.admin_github_ids.split(",")}

    def admin_by_login(self, github_id: int, login: str) -> bool:
        # Un compte de développement (identifiant négatif) ne garde pas ses droits
        # quand la connexion de développement est coupée (production)
        if github_id < 0 and not self.auth_dev_login:
            return False
        return login.lower() in {name.strip().lower() for name in self.admin_logins.split(",") if name.strip()}

    def is_admin(self, github_id: int, login: str) -> bool:
        return self.admin_by_id(github_id) or self.admin_by_login(github_id, login)


@lru_cache
def get_settings() -> Settings:
    return Settings()
