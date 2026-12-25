"""Cycle de vie d'une tentative de quiz :

    start   -> in_progress   (les questions sont envoyées à ce moment-là)
    submit  -> submitted     (score calculé, corrections révélées)
    forfeit -> forfeited     (l'élève a quitté l'écran : 0, rien n'est révélé)

Une tentative terminée ne peut plus changer d'état. Le quiz demande d'être
connecté, avec un nombre limité de tentatives par chapitre sur 24 h.
"""

import uuid
from datetime import timedelta

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.attempts import QuizAttempt
from app.auth import CurrentUser, SessionDep
from app.config import get_settings
from app.content.models import Chapter
from app.grading import UnknownQuestionError, grade_quiz
from app.routers.courses import get_chapter_or_404
from app.routers.exams import record_outcomes
from app.schemas import (
    ForfeitRequest,
    QuizQuestionPublic,
    QuizResult,
    QuizStart,
    QuizSubmission,
)
from app.timeutil import utcnow
from app.users import User
from app.observability import QUIZ_ATTEMPTS, QUIZ_SCORE

router = APIRouter(tags=["quiz"])


def _quiz_chapter_or_404(course_id: str, chapter_id: str) -> Chapter:
    chapter = get_chapter_or_404(course_id, chapter_id)
    if not chapter.quiz:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Ce chapitre n'a pas de quiz")
    return chapter


def _own_attempt_or_404(session: Session, attempt_id: uuid.UUID, user: User) -> QuizAttempt:
    attempt = session.get(QuizAttempt, attempt_id, with_for_update=True)
    # La tentative d'un autre élève est « introuvable » : on ne révèle pas qu'elle existe.
    if attempt is None or attempt.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Tentative introuvable")
    return attempt


def _check_daily_limit(session: Session, user: User, course_id: str, chapter_id: str) -> None:
    limit = get_settings().quiz_attempts_per_day
    since = utcnow() - timedelta(hours=24)
    recent = session.scalars(
        select(QuizAttempt.started_at)
        .where(
            QuizAttempt.user_id == user.id,
            QuizAttempt.course_id == course_id,
            QuizAttempt.chapter_id == chapter_id,
            QuizAttempt.started_at > since,
        )
        .order_by(QuizAttempt.started_at)
    ).all()
    if len(recent) >= limit:
        retry_at = recent[0] + timedelta(hours=24)
        raise HTTPException(
            status.HTTP_429_TOO_MANY_REQUESTS,
            {
                "message": f"Tu as utilisé tes {limit} tentatives des dernières 24 h.",
                "retry_at": retry_at.isoformat() + "Z",
            },
        )


@router.post("/api/courses/{course_id}/chapters/{chapter_id}/quiz/start")
def start_quiz(course_id: str, chapter_id: str, user: CurrentUser, session: SessionDep) -> QuizStart:
    chapter = _quiz_chapter_or_404(course_id, chapter_id)
    _check_daily_limit(session, user, course_id, chapter_id)
    attempt = QuizAttempt(
        user_id=user.id, course_id=course_id, chapter_id=chapter_id, max_score=chapter.quiz_points
    )
    session.add(attempt)
    session.commit()
    return QuizStart(
        attempt_id=attempt.id,
        max_score=attempt.max_score,
        questions=[
            QuizQuestionPublic(
                id=q.id, type=q.type, question=q.question, choices=q.choices, points=q.points
            )
            for q in chapter.quiz
        ],
    )


@router.post("/api/quiz-attempts/{attempt_id}/submit")
def submit_quiz(
    attempt_id: uuid.UUID, submission: QuizSubmission, user: CurrentUser, session: SessionDep
) -> QuizResult:
    attempt = _own_attempt_or_404(session, attempt_id, user)
    if attempt.status != "in_progress":
        raise HTTPException(status.HTTP_409_CONFLICT, f"Tentative déjà terminée ({attempt.status})")
    chapter = _quiz_chapter_or_404(attempt.course_id, attempt.chapter_id)
    try:
        results = grade_quiz(chapter.quiz, submission.answers)
    except UnknownQuestionError as exc:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(exc)) from exc

    attempt.finish("submitted", score=sum(r.points_earned for r in results))
    # Pour la page de révision : chaque réponse, juste ou fausse
    record_outcomes(session, user, attempt.course_id, [(chapter.id, r) for r in results], "quiz")
    session.commit()
    QUIZ_ATTEMPTS.labels(attempt.course_id, attempt.chapter_id, "soumis").inc()
    QUIZ_SCORE.labels(attempt.course_id).observe((attempt.score or 0) / max(1, attempt.max_score))
    return QuizResult(
        status="submitted", score=attempt.score or 0, max_score=attempt.max_score, results=results
    )


@router.post("/api/quiz-attempts/{attempt_id}/forfeit")
def forfeit_quiz(
    attempt_id: uuid.UUID, request: ForfeitRequest, user: CurrentUser, session: SessionDep
) -> QuizResult:
    attempt = _own_attempt_or_404(session, attempt_id, user)
    if attempt.status == "submitted":
        raise HTTPException(status.HTTP_409_CONFLICT, "Tentative déjà soumise")
    if attempt.status == "in_progress":  # idempotent si déjà abandonnée
        attempt.finish("forfeited", score=0, reason=request.reason)
        session.commit()
        QUIZ_ATTEMPTS.labels(attempt.course_id, attempt.chapter_id, "abandonne").inc()
    return QuizResult(
        status="forfeited",
        forfeit_reason=attempt.forfeit_reason,
        score=0,
        max_score=attempt.max_score,
    )
