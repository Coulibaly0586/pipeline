"""Backoffice : rôles, journal d'audit et propositions de contenu.

Rôles :
  - eleve   : aucun accès au backoffice ;
  - editeur : contenu des cours et glossaire (propositions de modification) ;
  - admin   : tout (utilisateurs, rôles, certificats, actualités, avis, journal).
Les comptes de ADMIN_GITHUB_IDS et ADMIN_LOGINS sont toujours admin : impossible
de perdre le dernier accès d'administration depuis le backoffice.

Pour un compte sans droit, les routes répondent 404 : on ne révèle pas
qu'une zone d'administration existe.
"""

import uuid
from datetime import datetime
from typing import Annotated, Any, Literal

from fastapi import Depends, HTTPException, status
from sqlalchemy import JSON, DateTime, ForeignKey, Integer, String, Uuid
from sqlalchemy.orm import Mapped, Session, mapped_column

from app.auth import CurrentUser
from app.config import get_settings
from app.db import Base
from app.timeutil import utcnow
from app.users import User

Role = Literal["eleve", "editeur", "admin"]
ROLES: tuple[Role, ...] = ("eleve", "editeur", "admin")


def role_of(user: User) -> Role:
    if get_settings().is_admin(user.github_id, user.login):
        return "admin"
    return user.role if user.role in ROLES else "eleve"  # type: ignore[return-value]


def _require(user: User, allowed: set[str]) -> User:
    if role_of(user) not in allowed:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Not Found")
    return user


def staff_user(user: CurrentUser) -> User:
    return _require(user, {"editeur", "admin"})


def admin_user(user: CurrentUser) -> User:
    return _require(user, {"admin"})


StaffUser = Annotated[User, Depends(staff_user)]
AdminUser = Annotated[User, Depends(admin_user)]


# ---------------------------------------------------------------- Journal d'audit


class AuditEntry(Base):
    """Une action faite dans le backoffice : qui, quoi, sur quoi, quand."""

    __tablename__ = "audit_log"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    actor_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), index=True)
    actor_login: Mapped[str] = mapped_column(String(100))  # gardé si le compte est supprimé
    action: Mapped[str] = mapped_column(String(50), index=True)
    target: Mapped[str] = mapped_column(String(300))
    details: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, index=True)


def audit(session: Session, actor: User, action: str, target: str, **details: Any) -> None:
    """Ajoute une ligne au journal (validée avec la transaction de l'action)."""
    session.add(AuditEntry(actor_id=actor.id, actor_login=actor.login, action=action, target=target, details=details))


# ---------------------------------------------------------------- Propositions de contenu


class ContentProposal(Base):
    """Une modification de contenu envoyée sous forme de pull request GitHub."""

    __tablename__ = "content_proposals"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    author_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), index=True)
    author_login: Mapped[str] = mapped_column(String(100))
    title: Mapped[str] = mapped_column(String(200))
    files: Mapped[list[str]] = mapped_column(JSON, default=list)  # chemins modifiés
    branch: Mapped[str] = mapped_column(String(200))
    pr_number: Mapped[int] = mapped_column(Integer)
    pr_url: Mapped[str] = mapped_column(String(500))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, index=True)
