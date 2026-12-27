"""Élèves, sessions de connexion et progression."""

from datetime import datetime

from sqlalchemy import BigInteger, Boolean, DateTime, ForeignKey, Integer, String, UniqueConstraint, false
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base
from app.timeutil import utcnow


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    # Identifiant GitHub (stable même si l'élève change de pseudo).
    # Les comptes de développement ont un identifiant négatif.
    github_id: Mapped[int] = mapped_column(BigInteger, unique=True)
    login: Mapped[str] = mapped_column(String(100))
    name: Mapped[str | None] = mapped_column(String(200))
    avatar_url: Mapped[str | None] = mapped_column(String(500))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    # Rôle dans le backoffice : eleve, editeur (contenu) ou admin (tout).
    # Les comptes de ADMIN_GITHUB_IDS et ADMIN_LOGINS sont toujours admin, quoi que dise cette colonne.
    role: Mapped[str] = mapped_column(String(20), default="eleve", server_default="eleve")
    # Compte suspendu : plus de connexion, sessions refusées
    suspended: Mapped[bool] = mapped_column(Boolean, default=False, server_default=false())
    # Profil public (/u/<login>) : certificats, projets finaux et badges ; désactivé par défaut
    public_profile: Mapped[bool] = mapped_column(Boolean, default=False, server_default=false())


class AuthSession(Base):
    __tablename__ = "auth_sessions"

    # On ne stocke que l'empreinte SHA-256 du jeton : une fuite de la base
    # ne permet pas de se connecter à la place des élèves.
    token_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    expires_at: Mapped[datetime] = mapped_column(DateTime)

    user: Mapped[User] = relationship(lazy="joined")


class StepProgress(Base):
    """Une ligne = une étape marquée comme faite par un élève."""

    __tablename__ = "step_progress"
    __table_args__ = (UniqueConstraint("user_id", "course_id", "chapter_id", "step_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    course_id: Mapped[str] = mapped_column(String(100))
    chapter_id: Mapped[str] = mapped_column(String(100))
    step_id: Mapped[str] = mapped_column(String(100))
    # True = validée automatiquement par `pipeline check`, False = cochée à la main
    verified: Mapped[bool] = mapped_column(Boolean, default=False)
    done_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
