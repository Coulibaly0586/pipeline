"""Recherche et chiffres de la plateforme (publics, sans compte)."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field

from app.auth import SessionDep, optional_user
from app.feedback import ChapterFeedback
from app.observability import FEEDBACK
from app.users import User

from app.content.loader import get_catalog, get_glossary
from app.search import normalize, search

router = APIRouter(tags=["découverte"])
OptionalUser = Annotated[User | None, Depends(optional_user)]


class SearchHit(BaseModel):
    course_id: str
    course_title: str
    chapter_id: str
    chapter_number: int
    chapter_title: str
    kind: str
    anchor: str
    title: str
    snippet: str


class Stats(BaseModel):
    courses_available: int
    courses_total: int
    chapters_available: int
    chapters_total: int
    steps: int
    checks: int
    quiz_questions: int
    hours: float


@router.get("/api/search")
def search_courses(
    q: str = Query(min_length=1, max_length=100), limit: int = Query(12, ge=1, le=30)
) -> list[SearchHit]:
    return [
        SearchHit(
            course_id=doc.course_id,
            course_title=doc.course_title,
            chapter_id=doc.chapter_id,
            chapter_number=doc.chapter_number,
            chapter_title=doc.chapter_title,
            kind=doc.kind,
            anchor=doc.anchor,
            title=doc.title,
            snippet=snippet,
        )
        for doc, snippet in search(q, limit)
    ]


@router.get("/api/stats")
def stats() -> Stats:
    """Chiffres réels affichés sur l'accueil : calculés depuis le contenu, jamais saisis à la main."""
    courses = [c for c in get_catalog().values() if c.kind == "cours"]  # les mises en situation à part
    chapters = [c for course in courses for c in course.chapters]
    return Stats(
        courses_available=sum(c.status == "available" for c in courses),
        courses_total=len(courses),
        chapters_available=len(chapters),
        chapters_total=sum(c.total_entries for c in courses),
        steps=sum(len(c.steps) for c in chapters),
        checks=sum(len(s.checks) for c in chapters for s in c.steps),
        quiz_questions=sum(len(c.quiz) for c in chapters),
        hours=round(sum(c.duration_minutes for c in chapters) / 60, 1),
    )


class GlossaryItem(BaseModel):
    id: str
    term: str
    aliases: list[str]
    definition: str
    see: str | None


@router.get("/api/glossary")
def glossary() -> list[GlossaryItem]:
    """Termes triés par ordre alphabétique (sans tenir compte des accents)."""
    entries = sorted(get_glossary().entries, key=lambda e: normalize(e.term))
    return [GlossaryItem(**e.model_dump()) for e in entries]


class FeedbackIn(BaseModel):
    course_id: str
    chapter_id: str
    helpful: bool
    comment: str | None = Field(default=None, max_length=500)


@router.post("/api/feedback", status_code=201)
def send_feedback(payload: FeedbackIn, session: SessionDep, user: OptionalUser) -> dict[str, str]:
    """Avis sur un chapitre, avec ou sans compte."""
    course = get_catalog().get(payload.course_id)
    if course is None or course.chapter(payload.chapter_id) is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Chapitre introuvable")
    comment = (payload.comment or "").strip() or None
    session.add(
        ChapterFeedback(
            course_id=payload.course_id,
            chapter_id=payload.chapter_id,
            helpful=payload.helpful,
            comment=comment,
            user_id=user.id if user else None,
        )
    )
    session.commit()
    FEEDBACK.labels(payload.course_id, "oui" if payload.helpful else "non").inc()
    return {"status": "merci"}
