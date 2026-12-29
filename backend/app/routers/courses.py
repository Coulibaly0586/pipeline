from fastapi import APIRouter, HTTPException, status

from app.content.loader import get_catalog
from app.content.models import Chapter, Course
from app.schemas import (
    ChapterLink,
    ChapterPublic,
    ChapterSummary,
    CourseDetail,
    MissionOut,
    CourseSummary,
    ModulePublic,
    ModuleRef,
    QuizSummary,
    SoonEntry,
    StepPublic,
)

router = APIRouter(prefix="/api/courses", tags=["cours"])


def get_course_or_404(course_id: str) -> Course:
    course = get_catalog().get(course_id)
    if course is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Cours introuvable")
    return course


def get_chapter_or_404(course_id: str, chapter_id: str) -> Chapter:
    chapter = get_course_or_404(course_id).chapter(chapter_id)
    if chapter is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Chapitre introuvable")
    return chapter


def _summary(course: Course) -> dict:
    return {
        "id": course.id,
        "kind": course.kind,
        "title": course.title,
        "description": course.description,
        "level": course.level,
        "status": course.status,
        "icon": course.icon,
        "fil_rouge": course.fil_rouge,
        "module_count": len(course.modules),
        "chapter_count": len(course.chapters),
        "total_chapters": course.total_entries,
        "duration_minutes": sum(c.duration_minutes for c in course.chapters),
    }


def _chapter_summary(chapter: Chapter) -> ChapterSummary:
    return ChapterSummary(
        id=chapter.id,
        number=chapter.number,
        title=chapter.title,
        duration_minutes=chapter.duration_minutes,
        max_score=chapter.practice_points + chapter.quiz_points,
        step_count=len(chapter.steps),
        quiz_points=chapter.quiz_points,
        projet=chapter.projet,
    )


def _link(chapter: Chapter | None) -> ChapterLink | None:
    if chapter is None:
        return None
    return ChapterLink(id=chapter.id, number=chapter.number, title=chapter.title)


@router.get("")
def list_courses() -> list[CourseSummary]:
    # Cours disponibles d'abord, puis ceux à venir
    courses = sorted(get_catalog().values(), key=lambda c: c.status != "available")
    return [CourseSummary(**_summary(course)) for course in courses]


@router.get("/{course_id}")
def get_course(course_id: str) -> CourseDetail:
    course = get_course_or_404(course_id)
    return CourseDetail(
        **_summary(course),
        mission=MissionOut(**course.mission.model_dump()) if course.mission else None,
        workdir=course.workdir,
        codespaces=course.codespaces,
        codespaces_note=course.codespaces_note,
        modules=[
            ModulePublic(
                number=module.number,
                title=module.title,
                description=module.description,
                entries=[
                    _chapter_summary(entry) if isinstance(entry, Chapter) else SoonEntry(title=entry.soon)
                    for entry in module.entries
                ],
            )
            for module in course.modules
        ],
    )


@router.get("/{course_id}/chapters/{chapter_id}")
def get_chapter(course_id: str, chapter_id: str) -> ChapterPublic:
    course = get_course_or_404(course_id)
    chapter = get_chapter_or_404(course_id, chapter_id)
    module = course.module_of(chapter_id)
    assert module is not None  # un chapitre chargé appartient toujours à un module
    # Chapitres disponibles dans l'ordre du programme, pour la navigation
    ordered = course.chapters
    index = next(i for i, c in enumerate(ordered) if c.id == chapter_id)
    return ChapterPublic(
        id=chapter.id,
        course_id=course.id,
        course_kind=course.kind,
        course_title=course.title,
        module=ModuleRef(number=module.number, title=module.title),
        number=chapter.number,
        title=chapter.title,
        duration_minutes=chapter.duration_minutes,
        objectives=chapter.objectives,
        projet=chapter.projet,
        theory=chapter.theory,
        steps=[
            StepPublic(
                id=step.id,
                title=step.title,
                points=step.points,
                body=step.body,
                hints=step.hints,
                checks=[check.name for check in step.checks],
                imprevu=step.imprevu,
            )
            for step in chapter.steps
        ],
        quiz=QuizSummary(question_count=len(chapter.quiz), points=chapter.quiz_points)
        if chapter.quiz
        else None,
        practice_points=chapter.practice_points,
        quiz_points=chapter.quiz_points,
        previous=_link(ordered[index - 1]) if index > 0 else None,
        next=_link(ordered[index + 1]) if index + 1 < len(ordered) else None,
    )
