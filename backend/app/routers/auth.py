import hashlib
import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.auth import (
    CurrentUser,
    GitHubClient,
    GitHubError,
    SessionDep,
    create_session,
    delete_session,
    get_github,
    upsert_user,
)
from app.backoffice import role_of
from app.config import get_settings
from app.observability import LOGINS
from app.schemas import AuthResult, DevLogin, GitHubCallback, Me, UserPublic
from app.users import User

router = APIRouter(tags=["comptes"])
log = logging.getLogger("pipeline")
GitHubDep = Annotated[GitHubClient, Depends(get_github)]


def _public(user: User) -> UserPublic:
    return UserPublic(id=user.id, login=user.login, name=user.name, avatar_url=user.avatar_url)


@router.get("/api/auth/config")
def auth_config(github: GitHubDep) -> dict[str, bool]:
    """Méthodes de connexion proposées par la page « Se connecter »."""
    return {"github": github.configured, "dev": get_settings().auth_dev_login}


@router.get("/api/auth/github/url")
def github_authorize_url(state: str, redirect_uri: str, github: GitHubDep) -> dict[str, str]:
    if not github.configured:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "Connexion GitHub non configurée")
    return {"url": github.authorize_url(state, redirect_uri)}


@router.post("/api/auth/github")
def github_login(payload: GitHubCallback, session: SessionDep, github: GitHubDep) -> AuthResult:
    if not github.configured:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "Connexion GitHub non configurée")
    try:
        profile = github.get_profile(github.exchange_code(payload.code, payload.redirect_uri))
    except GitHubError as exc:
        # Le motif exact (incorrect_client_credentials…) dans les journaux : c'est lui qui dit quoi corriger
        log.warning("connexion GitHub refusée", extra={"fields": {"motif": str(exc)}})
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc
    user = upsert_user(session, profile.id, profile.login, profile.name, profile.avatar_url)
    if user.suspended:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Compte suspendu")
    settings = get_settings()
    if settings.admin_by_login(user.github_id, user.login) and not settings.admin_by_id(user.github_id):
        # Le pseudo peut changer de propriétaire : on donne l'identifiant à déclarer à la place
        log.warning(
            "admin déclaré par son pseudo : préférer ADMIN_GITHUB_IDS",
            extra={"fields": {"login": user.login, "admin_github_ids": str(user.github_id)}},
        )
    LOGINS.labels("github").inc()
    return AuthResult(token=create_session(session, user), user=_public(user))


@router.post("/api/auth/dev")
def dev_login(payload: DevLogin, session: SessionDep) -> AuthResult:
    """Connexion sans GitHub, activée seulement si AUTH_DEV_LOGIN=true."""
    if not get_settings().auth_dev_login:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Not Found")
    login = payload.login.strip()[:100] or "dev"
    # Identifiant négatif et stable par pseudo (SHA-256, pas hash() qui change
    # à chaque redémarrage) : jamais en conflit avec un identifiant GitHub
    fake_id = -int(hashlib.sha256(login.encode()).hexdigest()[:12], 16) - 1
    user = upsert_user(session, fake_id, login, f"{login} (dev)", None)
    if user.suspended:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Compte suspendu")
    LOGINS.labels("dev").inc()
    return AuthResult(token=create_session(session, user), user=_public(user))


@router.post("/api/auth/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    session: SessionDep,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(HTTPBearer(auto_error=False))],
) -> Response:
    if credentials is not None:
        delete_session(session, credentials.credentials)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/api/me")
def me(user: CurrentUser) -> Me:
    settings = get_settings()
    role = role_of(user)
    return Me(
        user=_public(user),
        quiz_attempts_per_day=settings.quiz_attempts_per_day,
        is_admin=role == "admin",
        role=role,
        public_profile=user.public_profile,
    )
