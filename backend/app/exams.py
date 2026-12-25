"""Examens blancs et historique des réponses, question par question.

ExamAttempt : comme une tentative de quiz, mais sur des questions tirées au
hasard dans tout le cours, avec une limite de temps contrôlée PAR LE SERVEUR.

QuestionOutcome : chaque réponse donnée à une question (quiz, examen ou
révision). La page de révision reprend les questions dont la DERNIÈRE
réponse était fausse.
"""

import uuid
from datetime import datetime

from sqlalchemy import JSON, Boolean, DateTime, ForeignKey, Integer, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.attempts import AttemptStatus
from app.db import Base
from app.timeutil import utcnow


class ExamAttempt(Base):
    __tablename__ = "exam_attempts"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    course_id: Mapped[str] = mapped_column(String(100))
    format: Mapped[str] = mapped_column(String(20))
    # Références « chapitre/question », dans l'ordre présenté à l'élève
    questions: Mapped[list[str]] = mapped_column(JSON)
    status: Mapped[str] = mapped_column(String(20), default="in_progress")
    forfeit_reason: Mapped[str | None] = mapped_column(String(20))
    score: Mapped[int | None] = mapped_column(Integer)
    max_score: Mapped[int] = mapped_column(Integer)
    started_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, index=True)
    deadline: Mapped[datetime] = mapped_column(DateTime)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime)

    def finish(self, status: AttemptStatus, score: int, reason: str | None = None) -> None:
        self.status = status
        self.score = score
        self.forfeit_reason = reason
        self.finished_at = utcnow()


class QuestionOutcome(Base):
    __tablename__ = "question_outcomes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    course_id: Mapped[str] = mapped_column(String(100))
    chapter_id: Mapped[str] = mapped_column(String(100))
    question_id: Mapped[str] = mapped_column(String(100))
    correct: Mapped[bool] = mapped_column(Boolean)
    source: Mapped[str] = mapped_column(String(20))  # quiz, examen, revision
    answered_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, index=True)
