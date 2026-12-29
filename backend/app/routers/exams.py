"""Examen blanc sur tout un cours, et révision des questions ratées.

Examen : des questions tirées au hasard dans tous les quiz du cours, 1 point
chacune, avec une limite de temps décidée par le SERVEUR (le navigateur
n'affiche qu'un compte à rebours). Mêmes règles que les quiz : quitter
l'écran annule la tentative, et rien n'est révélé.

Révision : les questions ratées, puis revues de plus en plus tard (révision
espacée, voir app/spaced.py). On ne peut
réviser qu'une question déjà rencontrée : la révision ne révèle jamais les
réponses d'un quiz que l'élève n'a pas encore passé.
"""

import random
import uuid
from collections import defaultdict
from datetime import UTC, datetime, timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import CurrentUser, SessionDep, optional_user
from app.config import get_settings
from app.content.loader import get_catalog
from app.content.models import Chapter, Course, QuizQuestion
from app.exams import ExamAttempt, QuestionOutcome
from app.grading import UnknownQuestionError, grade_quiz
from app.spaced import INTERVALS, Schedule, schedule
from app.schemas import (
    ExamForfeitRequest,
    ExamFormat,
    ExamHistoryItem,
    ExamInfo,
    ExamModuleScore,
    ExamQuestionPublic,
    ExamResult,
    ExamStart,
    ExamStartRequest,
    QuestionResult,
    QuizQuestionPublic,
    QuizSubmission,
    RevisionAnswer,
    RevisionFeedback,
    RevisionItem,
    RevisionSummary,
)
from app.timeutil import utcnow
from app.users import User
from app.observability import EXAM_ATTEMPTS

router = APIRouter(tags=["examen et révision"])

FORMATS = {
    "complet": ExamFormat(id="complet", title="Examen complet", questions=55, minutes=90),
    "entrainement": ExamFormat(id="entrainement", title="Entraînement", questions=20, minutes=30),
}
PASS_PERCENT = 70  # seuil indicatif : Docker ne publie pas le seuil officiel du DCA
GRACE = timedelta(seconds=30)  # délai réseau toléré après la fin du temps

OptionalUser = Annotated[User | None, Depends(optional_user)]


def _utc(moment: datetime) -> datetime:
    return moment.replace(tzinfo=UTC)


def _course_or_404(course_id: str) -> Course:
    course = get_catalog().get(course_id)
    if course is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"Cours inconnu : {course_id}")
    if course.kind == "mission":
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Une mise en situation n'a pas d'examen blanc")
    return course


def _pool(course: Course) -> dict[str, tuple[Chapter, QuizQuestion]]:
    """Toutes les questions du cours, par référence « chapitre/question »."""
    return {f"{chapter.id}/{q.id}": (chapter, q) for chapter in course.chapters for q in chapter.quiz}


def record_outcomes(
    session: Session, user: User, course_id: str, refs: list[tuple[str, QuestionResult]], source: str
) -> None:
    """Garde la trace de chaque réponse (chapitre, question, juste ou fausse)."""
    for chapter_id, result in refs:
        session.add(
            QuestionOutcome(
                user_id=user.id,
                course_id=course_id,
                chapter_id=chapter_id,
                question_id=result.id.rsplit("/", 1)[-1],
                correct=result.correct,
                source=source,
            )
        )


def _recent_exams(session: Session, user: User, course_id: str) -> list[ExamAttempt]:
    since = utcnow() - timedelta(hours=24)
    return list(
        session.scalars(
            select(ExamAttempt)
            .where(ExamAttempt.user_id == user.id, ExamAttempt.course_id == course_id, ExamAttempt.started_at > since)
            .order_by(ExamAttempt.started_at)
        )
    )


# ---------------------------------------------------------------- examen


@router.get("/api/courses/{course_id}/exam")
def exam_info(course_id: str, user: OptionalUser, session: SessionDep) -> ExamInfo:
    course = _course_or_404(course_id)
    limit = get_settings().exam_attempts_per_day
    history: list[ExamHistoryItem] = []
    left = None
    if user is not None:
        left = max(0, limit - len(_recent_exams(session, user, course_id)))
        rows = session.scalars(
            select(ExamAttempt)
            .where(ExamAttempt.user_id == user.id, ExamAttempt.course_id == course_id)
            .order_by(ExamAttempt.started_at.desc())
            .limit(10)
        )
        history = [
            ExamHistoryItem(
                attempt_id=a.id,
                format=a.format,
                status=a.status,
                score=a.score,
                max_score=a.max_score,
                started_at=_utc(a.started_at),
            )
            for a in rows
        ]
    return ExamInfo(
        course_id=course.id,
        formats=list(FORMATS.values()),
        pass_percent=PASS_PERCENT,
        question_pool=len(_pool(course)),
        attempts_per_day=limit if user else None,
        attempts_left=left,
        history=history,
    )


@router.post("/api/courses/{course_id}/exam/start")
def start_exam(course_id: str, request: ExamStartRequest, user: CurrentUser, session: SessionDep) -> ExamStart:
    course = _course_or_404(course_id)
    limit = get_settings().exam_attempts_per_day
    recent = _recent_exams(session, user, course_id)
    if len(recent) >= limit:
        raise HTTPException(
            status.HTTP_429_TOO_MANY_REQUESTS,
            {
                "message": f"Tu as utilisé tes {limit} examens blancs des dernières 24 h.",
                "retry_at": _utc(recent[0].started_at + timedelta(hours=24)).isoformat(),
            },
        )
    fmt = FORMATS[request.format]
    pool = _pool(course)
    refs = random.SystemRandom().sample(sorted(pool), k=min(fmt.questions, len(pool)))
    now = utcnow()
    attempt = ExamAttempt(
        user_id=user.id,
        course_id=course_id,
        format=fmt.id,
        questions=refs,
        max_score=len(refs),
        started_at=now,
        deadline=now + timedelta(minutes=fmt.minutes),
    )
    session.add(attempt)
    session.commit()
    return ExamStart(
        attempt_id=attempt.id,
        max_score=attempt.max_score,
        deadline=_utc(attempt.deadline),
        seconds_left=fmt.minutes * 60,
        questions=[
            ExamQuestionPublic(
                id=ref,
                type=pool[ref][1].type,
                question=pool[ref][1].question,
                choices=pool[ref][1].choices,
                points=1,
                chapter_number=pool[ref][0].number,
            )
            for ref in refs
        ],
    )


def _own_exam_or_404(session: Session, attempt_id: uuid.UUID, user: User) -> ExamAttempt:
    attempt = session.get(ExamAttempt, attempt_id, with_for_update=True)
    if attempt is None or attempt.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Examen introuvable")
    return attempt


def _forfeited(attempt: ExamAttempt) -> ExamResult:
    return ExamResult(
        status="forfeited",
        forfeit_reason=attempt.forfeit_reason,
        score=0,
        max_score=attempt.max_score,
        percent=0,
        passed=False,
    )


@router.post("/api/exam-attempts/{attempt_id}/submit")
def submit_exam(
    attempt_id: uuid.UUID, submission: QuizSubmission, user: CurrentUser, session: SessionDep
) -> ExamResult:
    attempt = _own_exam_or_404(session, attempt_id, user)
    if attempt.status != "in_progress":
        raise HTTPException(status.HTTP_409_CONFLICT, f"Examen déjà terminé ({attempt.status})")
    if utcnow() > attempt.deadline + GRACE:
        attempt.finish("forfeited", score=0, reason="timeout")
        session.commit()
        EXAM_ATTEMPTS.labels(attempt.course_id, attempt.format, "temps-ecoule").inc()
        return _forfeited(attempt)

    course = _course_or_404(attempt.course_id)
    pool = _pool(course)
    missing = [ref for ref in attempt.questions if ref not in pool]
    if missing:  # une question a été retirée du cours pendant l'examen
        raise HTTPException(status.HTTP_409_CONFLICT, "Le cours a changé pendant l'examen, recommence.")
    # Chaque question vaut 1 point ; son identifiant est sa référence « chapitre/question »
    questions = [pool[ref][1].model_copy(update={"id": ref, "points": 1}) for ref in attempt.questions]
    try:
        results = grade_quiz(questions, submission.answers)
    except UnknownQuestionError as exc:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(exc)) from exc

    score = sum(r.points_earned for r in results)
    attempt.finish("submitted", score=score)
    record_outcomes(session, user, course.id, [(pool[r.id][0].id, r) for r in results], "examen")
    session.commit()

    by_module: dict[int, ExamModuleScore] = {}
    for result in results:
        module = course.module_of(pool[result.id][0].id)
        assert module is not None
        entry = by_module.setdefault(
            module.number, ExamModuleScore(number=module.number, title=module.title, correct=0, total=0)
        )
        entry.total += 1
        entry.correct += int(result.correct)
    percent = round(100 * score / attempt.max_score) if attempt.max_score else 0
    EXAM_ATTEMPTS.labels(course.id, attempt.format, "reussi" if percent >= PASS_PERCENT else "echoue").inc()
    return ExamResult(
        status="submitted",
        score=score,
        max_score=attempt.max_score,
        percent=percent,
        passed=percent >= PASS_PERCENT,
        modules=[by_module[n] for n in sorted(by_module)],
        results=results,
    )


@router.post("/api/exam-attempts/{attempt_id}/forfeit")
def forfeit_exam(
    attempt_id: uuid.UUID, request: ExamForfeitRequest, user: CurrentUser, session: SessionDep
) -> ExamResult:
    attempt = _own_exam_or_404(session, attempt_id, user)
    if attempt.status == "submitted":
        raise HTTPException(status.HTTP_409_CONFLICT, "Examen déjà soumis")
    if attempt.status == "in_progress":  # idempotent si déjà abandonné
        attempt.finish("forfeited", score=0, reason=request.reason)
        session.commit()
        EXAM_ATTEMPTS.labels(attempt.course_id, attempt.format, "abandonne").inc()
    return _forfeited(attempt)


# ---------------------------------------------------------------- révision


def _schedules(
    session: Session, user: User, only: tuple[str, str, str] | None = None
) -> dict[tuple[str, str, str], Schedule]:
    """Calendrier de révision de chaque question déjà ratée au moins une fois (ou d'une seule : only)."""
    keys = (QuestionOutcome.course_id, QuestionOutcome.chapter_id, QuestionOutcome.question_id)
    query = select(*keys, QuestionOutcome.answered_at, QuestionOutcome.correct).where(
        QuestionOutcome.user_id == user.id
    )
    if only is not None:
        query = query.where(*(column == value for column, value in zip(keys, only)))
    else:
        # Seulement l'historique des questions ratées au moins une fois : la page est
        # chargée souvent (pastille de l'en-tête), les réponses justes du premier coup sont la majorité
        missed = (
            select(*keys)
            .where(QuestionOutcome.user_id == user.id, QuestionOutcome.correct.is_(False))
            .distinct()
            .subquery()
        )
        query = query.join(
            missed,
            (QuestionOutcome.course_id == missed.c.course_id)
            & (QuestionOutcome.chapter_id == missed.c.chapter_id)
            & (QuestionOutcome.question_id == missed.c.question_id),
        )
    answers: dict[tuple[str, str, str], list[tuple[datetime, bool]]] = defaultdict(list)
    rows = session.execute(query.order_by(QuestionOutcome.answered_at, QuestionOutcome.id))
    for course_id, chapter_id, question_id, answered_at, correct in rows:
        answers[(course_id, chapter_id, question_id)].append((answered_at, correct))
    result = {}
    for key, history in answers.items():
        plan = schedule(history)
        if plan is not None:
            result[key] = plan
    return result


def _find_question(course_id: str, chapter_id: str, question_id: str) -> tuple[Chapter, int, QuizQuestion] | None:
    course = get_catalog().get(course_id)
    chapter = course.chapter(chapter_id) if course else None
    if chapter is None:
        return None
    position = next((i for i, q in enumerate(chapter.quiz) if q.id == question_id), None)
    return None if position is None else (chapter, position, chapter.quiz[position])


@router.get("/api/me/revision")
def revision_list(user: CurrentUser, session: SessionDep) -> list[RevisionItem]:
    """Les questions à revoir aujourd'hui (ratées, ou arrivées à échéance), dans l'ordre du cours."""
    now = utcnow()
    items: list[tuple[int, int, RevisionItem]] = []
    for (course_id, chapter_id, question_id), plan in _schedules(session, user).items():
        found = _find_question(course_id, chapter_id, question_id)
        if found is None or not plan.is_due(now):  # question retirée du cours, ou pas encore à revoir
            continue
        chapter, position, question = found
        items.append(
            (
                chapter.number,
                position,
                RevisionItem(
                    course_id=course_id,
                    chapter_id=chapter_id,
                    chapter_number=chapter.number,
                    chapter_title=chapter.title,
                    question=QuizQuestionPublic(
                        id=question.id,
                        type=question.type,
                        question=question.question,
                        choices=question.choices,
                        points=question.points,
                    ),
                    answered_at=_utc(plan.last_answered_at),
                    streak=plan.streak,
                ),
            )
        )
    return [item for _, _, item in sorted(items, key=lambda t: (t[2].course_id, t[0], t[1]))]


@router.get("/api/me/revision/summary")
def revision_summary(user: CurrentUser, session: SessionDep) -> RevisionSummary:
    """Où en est la révision : à revoir maintenant, programmées plus tard, maîtrisées."""
    now = utcnow()
    plans = [
        plan for key, plan in _schedules(session, user).items() if _find_question(*key) is not None
    ]
    upcoming = sorted(p.due_at for p in plans if p.due_at is not None and p.due_at > now)
    return RevisionSummary(
        due=sum(p.is_due(now) for p in plans),
        scheduled=len(upcoming),
        mastered=sum(p.mastered for p in plans),
        next_due_at=_utc(upcoming[0]) if upcoming else None,
        intervals_days=[interval.days for interval in INTERVALS],
    )


@router.post("/api/me/revision/answer")
def revision_answer(answer: RevisionAnswer, user: CurrentUser, session: SessionDep) -> RevisionFeedback:
    seen = session.scalar(
        select(QuestionOutcome.id).where(
            QuestionOutcome.user_id == user.id,
            QuestionOutcome.course_id == answer.course_id,
            QuestionOutcome.chapter_id == answer.chapter_id,
            QuestionOutcome.question_id == answer.question_id,
        )
    )
    found = _find_question(answer.course_id, answer.chapter_id, answer.question_id)
    # Jamais rencontrée = introuvable : la révision ne sert pas à lire les réponses d'avance
    if seen is None or found is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Question introuvable dans ta révision")
    question = found[2]
    [result] = grade_quiz([question], {question.id: answer.answer})
    record_outcomes(session, user, answer.course_id, [(answer.chapter_id, result)], "revision")
    session.commit()
    key = (answer.course_id, answer.chapter_id, answer.question_id)
    plan = _schedules(session, user, only=key).get(key)
    return RevisionFeedback(
        correct=result.correct,
        expected=question.answer,
        explanation=question.explanation,
        streak=plan.streak if plan else 0,
        next_review_at=_utc(plan.due_at) if plan and plan.due_at else None,
        mastered=bool(plan and plan.mastered),
    )
