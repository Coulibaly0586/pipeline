"""Backoffice : analyse pédagogique d'un cours (éditeurs et admins)."""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel

from app.analytics import course_analytics
from app.auth import SessionDep
from app.backoffice import StaffUser
from app.content.loader import get_catalog

router = APIRouter(prefix="/api/admin/analytics", tags=["backoffice : analyse"])


class ChapterFunnel(BaseModel):
    id: str
    number: int
    title: str
    started: int
    completed: int
    helpful: int
    feedback: int


class FailingCheck(BaseModel):
    name: str
    failures: int


class StepBlocker(BaseModel):
    chapter_id: str
    chapter_number: int
    step_id: str
    step_number: int
    step_title: str
    path: str
    attempts: int
    failures: int
    learners: int
    stuck: int
    success_rate: int
    avg_tries: float | None
    checks: list[FailingCheck]
    hint_learners: int = 0
    avg_hints: float | None = None
    hint_count: int = 0


class MissedQuestion(BaseModel):
    chapter_id: str
    chapter_number: int
    question_id: str
    question: str
    answers: int
    wrong: int
    wrong_rate: int
    path: str


class CourseRef(BaseModel):
    id: str
    title: str


class CourseAnalytics(BaseModel):
    course_id: str
    course_title: str
    days: int | None
    learners: int
    check_attempts: int
    chapters: list[ChapterFunnel]
    blockers: list[StepBlocker]
    steps_measured: int
    questions: list[MissedQuestion]
    courses: list[CourseRef]


@router.get("")
def analytics(
    _: StaffUser,
    session: SessionDep,
    course_id: Annotated[str, Query(max_length=100)] = "linux-essentiels",
    days: Annotated[int | None, Query(ge=1, le=365)] = None,  # None : depuis le début
) -> CourseAnalytics:
    catalog = get_catalog()
    course = catalog.get(course_id)
    if course is None or course.status != "available":
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Cours introuvable")
    data = course_analytics(session, course, days)
    courses = [CourseRef(id=c.id, title=c.title) for c in catalog.values() if c.status == "available"]
    return CourseAnalytics(**data, courses=courses)
