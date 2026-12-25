"""Administration : lire ce que les élèves pensent des chapitres.

Réservé aux logins listés dans ADMIN_LOGINS. Pour tout autre compte, la
route répond 404 : on ne révèle pas qu'une zone d'administration existe.
"""

from collections import defaultdict
from datetime import UTC
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select

from app.auth import CurrentUser, SessionDep
from app.config import get_settings
from app.content.loader import get_catalog
from app.feedback import ChapterFeedback
from app.schemas import ChapterFeedbackSummary, FeedbackComment
from app.users import User

router = APIRouter(prefix="/api/admin", tags=["administration"])


def admin_user(user: CurrentUser) -> User:
    if not get_settings().is_admin(user.login):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Not Found")
    return user


AdminUser = Annotated[User, Depends(admin_user)]


@router.get("/feedback")
def feedback_summary(_: AdminUser, session: SessionDep) -> list[ChapterFeedbackSummary]:
    """Avis par chapitre, les chapitres les moins utiles en premier."""
    grouped: dict[tuple[str, str], list[ChapterFeedback]] = defaultdict(list)
    for row in session.scalars(select(ChapterFeedback).order_by(ChapterFeedback.created_at.desc())):
        grouped[(row.course_id, row.chapter_id)].append(row)

    catalog = get_catalog()
    summaries = []
    for (course_id, chapter_id), rows in grouped.items():
        course = catalog.get(course_id)
        chapter = course.chapter(chapter_id) if course else None
        summaries.append(
            ChapterFeedbackSummary(
                course_id=course_id,
                chapter_id=chapter_id,
                chapter_number=chapter.number if chapter else None,
                chapter_title=chapter.title if chapter else chapter_id,
                helpful=sum(r.helpful for r in rows),
                not_helpful=sum(not r.helpful for r in rows),
                comments=[
                    FeedbackComment(helpful=r.helpful, comment=r.comment, created_at=r.created_at.replace(tzinfo=UTC))
                    for r in rows
                    if r.comment
                ][:20],
            )
        )
    # Le plus de « non » en premier, puis la plus forte proportion de « non »
    return sorted(
        summaries,
        key=lambda s: (-s.not_helpful, -s.not_helpful / max(1, s.helpful + s.not_helpful), s.chapter_number or 0),
    )
