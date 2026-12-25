"""Tentatives de quiz, enregistrées côté serveur.

Le navigateur ne peut pas être forcé à rester sur la page : il signale qu'on
l'a quittée. C'est le SERVEUR qui décide : une tentative abandonnée vaut 0,
définitivement, et ses réponses ne sont jamais révélées.
"""

import uuid
from datetime import datetime
from typing import Literal

from sqlalchemy import DateTime, ForeignKey, Integer, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base
from app.timeutil import utcnow

AttemptStatus = Literal["in_progress", "submitted", "forfeited"]
ForfeitReason = Literal["visibility", "blur", "fullscreen", "navigation"]


class QuizAttempt(Base):
    __tablename__ = "quiz_attempts"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    course_id: Mapped[str] = mapped_column(String(100))
    chapter_id: Mapped[str] = mapped_column(String(100))
    status: Mapped[str] = mapped_column(String(20), default="in_progress")
    forfeit_reason: Mapped[str | None] = mapped_column(String(20))
    score: Mapped[int | None] = mapped_column(Integer)
    max_score: Mapped[int] = mapped_column(Integer)
    started_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, index=True)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime)

    def finish(self, status: AttemptStatus, score: int, reason: str | None = None) -> None:
        self.status = status
        self.score = score
        self.forfeit_reason = reason
        self.finished_at = utcnow()
