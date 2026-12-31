"""Authentification : sessions par jeton porteur (Bearer) et OAuth GitHub.

Le navigateur ne voit jamais l'API : Next.js garde le jeton dans un cookie
httpOnly et le transmet dans l'en-tête Authorization.
"""

import hashlib
import secrets
from dataclasses import dataclass
from datetime import timedelta
from typing import Annotated
from urllib.parse import urlencode

import httpx
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db import get_session
from app.timeutil import utcnow
from app.users import AuthSession, User

SessionDep = Annotated[Session, Depends(get_session)]
_bearer = HTTPBearer(auto_error=False)


def _hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def create_session(session: Session, user: User) -> str:
    token = secrets.token_urlsafe(32)
    session.add(
        AuthSession(
            token_hash=_hash(token),
            user_id=user.id,
            expires_at=utcnow() + timedelta(days=get_settings().session_days),
        )
    )
    session.commit()
    return token


def delete_session(session: Session, token: str) -> None:
    auth = session.get(AuthSession, _hash(token))
    if auth is not None:
        session.delete(auth)
        session.commit()


def optional_user(
    session: SessionDep,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
) -> User | None:
    if credentials is None:
        return None
    auth = session.scalar(
        select(AuthSession).where(
            AuthSession.token_hash == _hash(credentials.credentials),
            AuthSession.expires_at > utcnow(),
        )
    )
    # Un compte suspendu est traité comme déconnecté
    return auth.user if auth and not auth.user.suspended else None


def current_user(user: Annotated[User | None, Depends(optional_user)]) -> User:
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Connexion requise")
    return user


CurrentUser = Annotated[User, Depends(current_user)]


def upsert_user(session: Session, github_id: int, login: str, name: str | None, avatar: str | None) -> User:
    user = session.scalar(select(User).where(User.github_id == github_id))
    if user is None:
        user = User(github_id=github_id, login=login)
        session.add(user)
    user.login, user.name, user.avatar_url = login, name, avatar
    session.commit()
    return user


# ---------------------------------------------------------------- GitHub


@dataclass
class GitHubProfile:
    id: int
    login: str
    name: str | None
    avatar_url: str | None


class GitHubError(Exception):
    """Un échec du flux OAuth, avec le motif exact (journalisé, jamais montré à l'élève)."""


# Les refus de GitHub à l'échange du code, et ce qu'il faut vérifier (docs.github.com, « Troubleshooting OAuth App access token request errors »)
CONSEILS_OAUTH = {
    "incorrect_client_credentials": "GITHUB_CLIENT_ID ou GITHUB_CLIENT_SECRET ne correspond pas à l'application GitHub (secret régénéré ? backend redémarré ?)",
    "redirect_uri_mismatch": "l'adresse de retour ne correspond pas à l'« Authorization callback URL » de l'application GitHub",
    "bad_verification_code": "code expiré ou déjà utilisé (double clic, retour arrière du navigateur) : il suffit de réessayer",
    "unverified_user_email": "l'élève doit d'abord vérifier son adresse e-mail sur GitHub",
}


class GitHubClient:
    """Les 3 appels du flux OAuth « authorization code » de GitHub."""

    def __init__(self, client_id: str, client_secret: str, transport: httpx.BaseTransport | None = None) -> None:
        self.client_id = client_id
        self.client_secret = client_secret
        self._transport = transport  # pour les tests (httpx.MockTransport)

    def _client(self) -> httpx.Client:
        return httpx.Client(transport=self._transport, timeout=10)

    @property
    def configured(self) -> bool:
        return bool(self.client_id and self.client_secret)

    def authorize_url(self, state: str, redirect_uri: str) -> str:
        query = urlencode(
            {
                "client_id": self.client_id,
                "redirect_uri": redirect_uri,
                "state": state,
                "scope": "read:user",
                "allow_signup": "true",
            }
        )
        return f"https://github.com/login/oauth/authorize?{query}"

    def exchange_code(self, code: str, redirect_uri: str) -> str:
        try:
            with self._client() as client:
                response = client.post(
                    "https://github.com/login/oauth/access_token",
                    data={
                        "client_id": self.client_id,
                        "client_secret": self.client_secret,
                        "code": code,
                        "redirect_uri": redirect_uri,
                    },
                    headers={"Accept": "application/json"},
                )
        except httpx.HTTPError as exc:
            raise GitHubError(f"GitHub injoignable depuis l'API : {type(exc).__name__}") from exc
        try:
            data = response.json() if response.is_success else {}
        except ValueError:
            data = {}
        token = data.get("access_token")
        if not token:
            # GitHub répond 200 avec {"error": …} : c'est ce motif qui dit quoi corriger
            motif = data.get("error") or f"HTTP {response.status_code}"
            conseil = CONSEILS_OAUTH.get(motif, data.get("error_description") or "réponse inattendue de GitHub")
            raise GitHubError(f"code OAuth refusé par GitHub : {motif} ({conseil})")
        return token

    def get_profile(self, access_token: str) -> GitHubProfile:
        try:
            with self._client() as client:
                response = client.get(
                    "https://api.github.com/user",
                    headers={"Authorization": f"Bearer {access_token}", "Accept": "application/vnd.github+json"},
                )
        except httpx.HTTPError as exc:
            raise GitHubError(f"GitHub injoignable depuis l'API : {type(exc).__name__}") from exc
        if not response.is_success:
            raise GitHubError(f"profil GitHub inaccessible : HTTP {response.status_code}")
        data = response.json()
        return GitHubProfile(data["id"], data["login"], data.get("name"), data.get("avatar_url"))


def get_github() -> GitHubClient:
    settings = get_settings()
    return GitHubClient(settings.github_client_id, settings.github_client_secret)
