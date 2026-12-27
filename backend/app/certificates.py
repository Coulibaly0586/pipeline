"""Certificats de fin de cours et activité de l'élève.

Un certificat n'est délivré que pour un cours VRAIMENT validé : chaque étape
validée par `pipeline check` (pas seulement cochée) et au moins 70 % à chaque
quiz, la même règle que les badges. Il porte un identifiant aléatoire (UUID 4)
pour être partagé et vérifié publiquement, sans exposer d'identifiant interne.
Le titre et les chiffres du cours sont figés à la délivrance.
"""

import uuid
from collections import defaultdict
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, UniqueConstraint, Uuid, func, select
from sqlalchemy.orm import Mapped, Session, mapped_column

from app.attempts import QuizAttempt
from app.content.models import Course
from app.db import Base
from app.timeutil import utcnow
from app.users import StepProgress

QUIZ_THRESHOLD = 0.7
PARIS = ZoneInfo("Europe/Paris")
ACTIVITY_DAYS = 84  # 12 semaines affichées sur le profil


class Certificate(Base):
    __tablename__ = "certificates"
    __table_args__ = (UniqueConstraint("user_id", "course_id"),)

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    course_id: Mapped[str] = mapped_column(String(100))
    course_title: Mapped[str] = mapped_column(String(200))
    chapters: Mapped[int] = mapped_column(Integer)
    hours: Mapped[float] = mapped_column(Float)
    quiz_percent: Mapped[int] = mapped_column(Integer)  # moyenne des meilleurs quiz
    issued_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)


def validated_chapters(session: Session, user_id: int, course: Course) -> set[str]:
    """Les chapitres validés d'un cours : toutes les étapes vérifiées et quiz >= 70 % (s'il existe)."""
    verified: dict[str, set[str]] = defaultdict(set)
    rows = session.execute(
        select(StepProgress.chapter_id, StepProgress.step_id).where(
            StepProgress.user_id == user_id, StepProgress.course_id == course.id, StepProgress.verified.is_(True)
        )
    )
    for chapter_id, step_id in rows:
        verified[chapter_id].add(step_id)
    best = dict(
        session.execute(
            select(QuizAttempt.chapter_id, func.max(QuizAttempt.score))
            .where(
                QuizAttempt.user_id == user_id,
                QuizAttempt.course_id == course.id,
                QuizAttempt.status == "submitted",
            )
            .group_by(QuizAttempt.chapter_id)
        ).all()
    )
    return {
        chapter.id
        for chapter in course.chapters
        if {s.id for s in chapter.steps} <= verified[chapter.id]
        and (chapter.quiz_points == 0 or (best.get(chapter.id) or 0) >= chapter.quiz_points * QUIZ_THRESHOLD)
    }


def course_status(session: Session, user_id: int, course: Course) -> dict:
    """Chapitres validés (étapes vérifiées + quiz >= 70 %) et moyenne des quiz."""
    verified: dict[str, set[str]] = defaultdict(set)
    rows = session.execute(
        select(StepProgress.chapter_id, StepProgress.step_id).where(
            StepProgress.user_id == user_id, StepProgress.course_id == course.id, StepProgress.verified.is_(True)
        )
    )
    for chapter_id, step_id in rows:
        verified[chapter_id].add(step_id)
    best = dict(
        session.execute(
            select(QuizAttempt.chapter_id, func.max(QuizAttempt.score))
            .where(
                QuizAttempt.user_id == user_id,
                QuizAttempt.course_id == course.id,
                QuizAttempt.status == "submitted",
            )
            .group_by(QuizAttempt.chapter_id)
        ).all()
    )
    validated = 0
    quiz_scores, quiz_max = 0, 0
    for chapter in course.chapters:
        steps_ok = {s.id for s in chapter.steps} <= verified[chapter.id]
        score = best.get(chapter.id) or 0
        quiz_ok = chapter.quiz_points == 0 or score >= chapter.quiz_points * QUIZ_THRESHOLD
        validated += steps_ok and quiz_ok
        quiz_scores += min(score, chapter.quiz_points)
        quiz_max += chapter.quiz_points
    total = len(course.chapters)
    return {
        "validated": validated,
        "total": total,
        "eligible": course.status == "available" and total > 0 and validated == total,
        "quiz_percent": round(100 * quiz_scores / quiz_max) if quiz_max else 100,
    }


def activity(session: Session, user_id: int, today: date | None = None) -> dict:
    """Jours d'activité (heure de Paris) : étapes faites et quiz rendus."""
    stamps = list(session.scalars(select(StepProgress.done_at).where(StepProgress.user_id == user_id)))
    stamps += [
        s
        for s in session.scalars(
            select(QuizAttempt.finished_at).where(
                QuizAttempt.user_id == user_id, QuizAttempt.status == "submitted"
            )
        )
        if s is not None
    ]
    utc = ZoneInfo("UTC")
    days = {s.replace(tzinfo=utc).astimezone(PARIS).date() for s in stamps}
    today = today or datetime.now(PARIS).date()

    # Série en cours : jours consécutifs jusqu'à aujourd'hui (ou hier, la journée n'est pas finie)
    streak = 0
    cursor = today if today in days else today - timedelta(days=1)
    while cursor in days:
        streak += 1
        cursor -= timedelta(days=1)

    best, run, previous = 0, 0, None
    for day in sorted(days):
        run = run + 1 if previous is not None and day - previous == timedelta(days=1) else 1
        best = max(best, run)
        previous = day

    start = today - timedelta(days=ACTIVITY_DAYS - 1)
    return {
        "days": sorted(d.isoformat() for d in days if d >= start),
        "streak": streak,
        "best_streak": best,
        "active_days": len(days),
        "today": today.isoformat(),
    }
