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
    pass


class GitHubClient:
    """Les 3 appels du flux OAuth « authorization code » de GitHub."""

    def __init__(self, client_id: str, client_secret: str) -> None:
        self.client_id = client_id
        self.client_secret = client_secret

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
        response = httpx.post(
            "https://github.com/login/oauth/access_token",
            data={
                "client_id": self.client_id,
                "client_secret": self.client_secret,
                "code": code,
                "redirect_uri": redirect_uri,
            },
            headers={"Accept": "application/json"},
            timeout=10,
        )
        token = response.json().get("access_token") if response.is_success else None
        if not token:
            raise GitHubError("code OAuth refusé par GitHub")
        return token

    def get_profile(self, access_token: str) -> GitHubProfile:
        response = httpx.get(
            "https://api.github.com/user",
            headers={"Authorization": f"Bearer {access_token}", "Accept": "application/vnd.github+json"},
            timeout=10,
        )
        if not response.is_success:
            raise GitHubError("profil GitHub inaccessible")
        data = response.json()
        return GitHubProfile(data["id"], data["login"], data.get("name"), data.get("avatar_url"))


def get_github() -> GitHubClient:
    settings = get_settings()
    return GitHubClient(settings.github_client_id, settings.github_client_secret)
