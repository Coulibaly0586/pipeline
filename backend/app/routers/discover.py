"""Recherche et chiffres de la plateforme (publics, sans compte)."""

from fastapi import APIRouter, Query
from pydantic import BaseModel

from app.content.loader import get_catalog
from app.search import search

router = APIRouter(tags=["découverte"])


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
    courses = list(get_catalog().values())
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
