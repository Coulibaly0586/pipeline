from collections import defaultdict
from datetime import timedelta

from fastapi import APIRouter, HTTPException, Response, status
from sqlalchemy import delete, func, select

from app.analytics import HintReveal
from app.attempts import QuizAttempt
from app.auth import CurrentUser, SessionDep
from app.content.loader import get_catalog
from app.schemas import ChapterProgressOut, HintRevealIn, ProgressImport, StepUpdate
from app.timeutil import utcnow
from app.users import StepProgress

router = APIRouter(prefix="/api/me/progress", tags=["progression"])


def _valid_step_ids(course_id: str, chapter_id: str) -> set[str] | None:
    course = get_catalog().get(course_id)
    chapter = course.chapter(chapter_id) if course else None
    return {step.id for step in chapter.steps} if chapter else None


@router.get("")
def get_progress(user: CurrentUser, session: SessionDep) -> list[ChapterProgressOut]:
    """Toute la progression de l'élève, chapitre par chapitre."""
    data: dict[tuple[str, str], dict] = defaultdict(
        lambda: {"steps": [], "verified": [], "best_quiz": None, "attempts_24h": 0}
    )
    for row in session.scalars(select(StepProgress).where(StepProgress.user_id == user.id)):
        data[(row.course_id, row.chapter_id)]["steps"].append(row.step_id)
        if row.verified:
            data[(row.course_id, row.chapter_id)]["verified"].append(row.step_id)

    best = session.execute(
        select(QuizAttempt.course_id, QuizAttempt.chapter_id, func.max(QuizAttempt.score))
        .where(QuizAttempt.user_id == user.id, QuizAttempt.status == "submitted")
        .group_by(QuizAttempt.course_id, QuizAttempt.chapter_id)
    )
    for course_id, chapter_id, score in best:
        data[(course_id, chapter_id)]["best_quiz"] = score

    recent = session.execute(
        select(QuizAttempt.course_id, QuizAttempt.chapter_id, func.count())
        .where(QuizAttempt.user_id == user.id, QuizAttempt.started_at > utcnow() - timedelta(hours=24))
        .group_by(QuizAttempt.course_id, QuizAttempt.chapter_id)
    )
    for course_id, chapter_id, count in recent:
        data[(course_id, chapter_id)]["attempts_24h"] = count

    return [
        ChapterProgressOut(course_id=course_id, chapter_id=chapter_id, **values)
        for (course_id, chapter_id), values in sorted(data.items())
    ]


@router.put("/steps", status_code=status.HTTP_204_NO_CONTENT)
def set_step(update: StepUpdate, user: CurrentUser, session: SessionDep) -> Response:
    valid = _valid_step_ids(update.course_id, update.chapter_id)
    if valid is None or update.step_id not in valid:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Étape introuvable")

    where = (
        StepProgress.user_id == user.id,
        StepProgress.course_id == update.course_id,
        StepProgress.chapter_id == update.chapter_id,
        StepProgress.step_id == update.step_id,
    )
    exists = session.scalar(select(StepProgress.id).where(*where))
    if update.done and exists is None:
        session.add(
            StepProgress(
                user_id=user.id,
                course_id=update.course_id,
                chapter_id=update.chapter_id,
                step_id=update.step_id,
            )
        )
    elif not update.done and exists is not None:
        session.execute(delete(StepProgress).where(*where))
    session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/import", status_code=status.HTTP_204_NO_CONTENT)
def import_progress(payload: ProgressImport, user: CurrentUser, session: SessionDep) -> Response:
    """Fusionne la progression faite avant la connexion (stockée dans le navigateur).
    Les étapes inconnues sont ignorées. Les scores de quiz ne s'importent pas :
    seules les tentatives passées sur le serveur comptent."""
    existing = {
        (r.course_id, r.chapter_id, r.step_id)
        for r in session.scalars(select(StepProgress).where(StepProgress.user_id == user.id))
    }
    for item in payload.items:
        valid = _valid_step_ids(item.course_id, item.chapter_id) or set()
        for step_id in set(item.steps) & valid:
            if (item.course_id, item.chapter_id, step_id) not in existing:
                session.add(
                    StepProgress(
                        user_id=user.id,
                        course_id=item.course_id,
                        chapter_id=item.chapter_id,
                        step_id=step_id,
                    )
                )
    session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/hints", status_code=status.HTTP_204_NO_CONTENT)
def reveal_hint(reveal: HintRevealIn, user: CurrentUser, session: SessionDep) -> Response:
    """Enregistre un indice révélé (site ou CLI), pour repérer les consignes à clarifier."""
    course = get_catalog().get(reveal.course_id)
    chapter = course.chapter(reveal.chapter_id) if course else None
    step = next((s for s in chapter.steps if s.id == reveal.step_id), None) if chapter else None
    if step is None or not 1 <= reveal.level <= len(step.hints):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Indice introuvable")
    # Révéler l'indice 3, c'est avoir vu les indices 1 et 2 : on enregistre chaque niveau une fois
    known = set(
        session.scalars(
            select(HintReveal.level).where(
                HintReveal.user_id == user.id,
                HintReveal.course_id == reveal.course_id,
                HintReveal.chapter_id == chapter.id,
                HintReveal.step_id == step.id,
            )
        )
    )
    for level in range(1, reveal.level + 1):
        if level not in known:
            session.add(
                HintReveal(
                    user_id=user.id,
                    course_id=reveal.course_id,
                    chapter_id=chapter.id,
                    step_id=step.id,
                    level=level,
                    source=reveal.source,
                )
            )
    session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
