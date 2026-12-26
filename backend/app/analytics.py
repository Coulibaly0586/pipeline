"""Analyse pédagogique : où les élèves bloquent, abandonnent ou se trompent.

Sources :
  - check_attempts : chaque `pipeline check` (réussi ou non), avec les numéros
    des vérifications ratées. La sortie des commandes n'est JAMAIS conservée :
    elle peut contenir des informations de la machine de l'élève ;
  - step_progress et quiz_attempts : début et fin de chaque chapitre ;
  - question_outcomes : chaque réponse aux quiz, examens et révisions ;
  - chapter_feedback : « ce chapitre t'a aidé ? ».
"""

from collections import defaultdict
from datetime import datetime, timedelta

from sqlalchemy import JSON, Boolean, DateTime, ForeignKey, Integer, String, UniqueConstraint, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Mapped, Session, mapped_column

from app.attempts import QuizAttempt
from app.content.loader import get_catalog
from app.content.models import Course
from app.db import Base
from app.exams import QuestionOutcome
from app.feedback import ChapterFeedback
from app.timeutil import utcnow
from app.users import StepProgress


MIN_ANSWERS = 3


class CheckAttempt(Base):
    """Un passage de `pipeline check` sur une étape."""

    __tablename__ = "check_attempts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    course_id: Mapped[str] = mapped_column(String(100), index=True)
    chapter_id: Mapped[str] = mapped_column(String(100))
    step_id: Mapped[str] = mapped_column(String(100))
    passed: Mapped[bool] = mapped_column(Boolean)
    failed_checks: Mapped[list[int]] = mapped_column(JSON, default=list)  # numéros des vérifications ratées
    at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, index=True)


class HintReveal(Base):
    """Un indice révélé par un élève (site ou CLI). Un seul enregistrement par niveau."""

    __tablename__ = "hint_reveals"
    __table_args__ = (UniqueConstraint("user_id", "course_id", "chapter_id", "step_id", "level"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    course_id: Mapped[str] = mapped_column(String(100), index=True)
    chapter_id: Mapped[str] = mapped_column(String(100))
    step_id: Mapped[str] = mapped_column(String(100))
    level: Mapped[int] = mapped_column(Integer)  # 1 = premier indice
    source: Mapped[str] = mapped_column(String(10))  # site ou cli
    at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, index=True)


def record_hint_reveal(
    session: Session, user_id: int, course_id: str, chapter_id: str, step_id: str, level: int, source: str
) -> bool:
    """Enregistre un indice révélé (site ou CLI). False si l'indice n'existe pas.

    Révéler l'indice 3, c'est avoir vu les indices 1 et 2 : chaque niveau est enregistré une fois.
    """
    course = get_catalog().get(course_id)
    chapter = course.chapter(chapter_id) if course else None
    step = next((s for s in chapter.steps if s.id == step_id), None) if chapter else None
    if step is None or not 1 <= level <= len(step.hints):
        return False
    known = set(
        session.scalars(
            select(HintReveal.level).where(
                HintReveal.user_id == user_id,
                HintReveal.course_id == course_id,
                HintReveal.chapter_id == chapter.id,
                HintReveal.step_id == step.id,
            )
        )
    )
    for missing in sorted(set(range(1, level + 1)) - known):
        # Deux révélations simultanées (double clic, site et CLI en même temps) peuvent
        # insérer le même niveau : la contrainte d'unicité tranche, sans perdre les autres
        try:
            with session.begin_nested():
                session.add(
                    HintReveal(
                        user_id=user_id,
                        course_id=course_id,
                        chapter_id=chapter.id,
                        step_id=step.id,
                        level=missing,
                        source=source,
                    )
                )
        except IntegrityError:
            pass  # déjà enregistré par l'autre requête
    session.commit()
    return True


def course_analytics(session: Session, course: Course, days: int | None) -> dict:
    """Entonnoir par chapitre, étapes bloquantes et questions les plus ratées d'un cours."""
    since = utcnow() - timedelta(days=days) if days else None

    # ------------------------------------------------ entonnoir : commencé, terminé
    steps_done: dict[tuple[int, str], set[str]] = defaultdict(set)
    started: dict[str, set[int]] = defaultdict(set)
    for user_id, chapter_id, step_id in session.execute(
        select(StepProgress.user_id, StepProgress.chapter_id, StepProgress.step_id).where(
            StepProgress.course_id == course.id
        )
    ):
        steps_done[(user_id, chapter_id)].add(step_id)
        started[chapter_id].add(user_id)
    quiz_done: dict[str, set[int]] = defaultdict(set)
    for user_id, chapter_id, status in session.execute(
        select(QuizAttempt.user_id, QuizAttempt.chapter_id, QuizAttempt.status).where(QuizAttempt.course_id == course.id)
    ):
        started[chapter_id].add(user_id)
        if status == "submitted":
            quiz_done[chapter_id].add(user_id)

    feedback: dict[str, list[bool]] = defaultdict(list)
    for chapter_id, helpful in session.execute(
        select(ChapterFeedback.chapter_id, ChapterFeedback.helpful).where(ChapterFeedback.course_id == course.id)
    ):
        feedback[chapter_id].append(helpful)

    # ------------------------------------------------ passages de pipeline check
    query = select(CheckAttempt).where(CheckAttempt.course_id == course.id)
    if since:
        query = query.where(CheckAttempt.at >= since)
    attempts: dict[tuple[str, str], list[CheckAttempt]] = defaultdict(list)
    for row in session.scalars(query.order_by(CheckAttempt.at, CheckAttempt.id)):
        attempts[(row.chapter_id, row.step_id)].append(row)

    # Indices : le niveau le plus haut atteint par chaque élève, étape par étape
    hint_query = select(HintReveal.user_id, HintReveal.chapter_id, HintReveal.step_id, HintReveal.level).where(
        HintReveal.course_id == course.id
    )
    if since:
        hint_query = hint_query.where(HintReveal.at >= since)
    hint_levels: dict[tuple[str, str], dict[int, int]] = defaultdict(dict)
    for user_id, chapter_id, step_id, level in session.execute(hint_query):
        levels = hint_levels[(chapter_id, step_id)]
        levels[user_id] = max(levels.get(user_id, 0), level)

    chapters, blockers = [], []
    for chapter in course.chapters:
        step_ids = {s.id for s in chapter.steps}
        has_quiz = bool(chapter.quiz)
        completed = {
            user_id
            for user_id in started[chapter.id]
            if step_ids <= steps_done[(user_id, chapter.id)] and (not has_quiz or user_id in quiz_done[chapter.id])
        }
        votes = feedback[chapter.id]
        chapters.append(
            {
                "id": chapter.id,
                "number": chapter.number,
                "title": chapter.title,
                "started": len(started[chapter.id]),
                "completed": len(completed),
                "helpful": sum(votes),
                "feedback": len(votes),
            }
        )
        for index, step in enumerate(chapter.steps):
            rows = attempts.get((chapter.id, step.id), [])
            levels = hint_levels.get((chapter.id, step.id), {})
            hints = {
                "hint_learners": len(levels),
                "avg_hints": round(sum(levels.values()) / len(levels), 1) if levels else None,
                "hint_count": len(step.hints),
            }
            if not rows:
                if levels:  # des indices demandés sans passage de pipeline check : à signaler quand même
                    blockers.append(_empty_blocker(course, chapter, index, step) | hints)
                continue
            by_user: dict[int, list[CheckAttempt]] = defaultdict(list)
            for row in rows:
                by_user[row.user_id].append(row)
            passers = {u for u, rs in by_user.items() if any(r.passed for r in rs)}
            # Tentatives jusqu'à la première réussite, pour ceux qui ont réussi
            tries = [next(i for i, r in enumerate(rs, 1) if r.passed) for u, rs in by_user.items() if u in passers]
            failed_counts: dict[int, int] = defaultdict(int)
            for row in rows:
                for check_index in row.failed_checks or []:
                    failed_counts[check_index] += 1
            failures = sum(not r.passed for r in rows)
            blockers.append(
                {
                    "chapter_id": chapter.id,
                    "chapter_number": chapter.number,
                    "step_id": step.id,
                    "step_number": index + 1,
                    "step_title": step.title,
                    "path": f"{course.id}/chapters/{chapter.id}/steps/{step.id}.md",
                    "attempts": len(rows),
                    "failures": failures,
                    "learners": len(by_user),
                    "stuck": len(by_user) - len(passers),
                    "success_rate": round(100 * len(passers) / len(by_user)),
                    "avg_tries": round(sum(tries) / len(tries), 1) if tries else None,
                    "checks": sorted(
                        (
                            {"name": step.checks[i].name, "failures": n}
                            for i, n in failed_counts.items()
                            if 0 <= i < len(step.checks)
                        ),
                        key=lambda c: -c["failures"],
                    ),
                }
                | hints
            )
    # Une vraie difficulté : un élève bloqué, 2 essais ou plus en moyenne, ou un passage sur deux en échec.
    # Les étapes qui bloquent le plus d'élèves d'abord, puis celles qui échouent le plus.
    def difficult(b: dict) -> bool:
        return (
            b["stuck"] > 0
            or (b["avg_tries"] or 0) >= 2
            or (b["attempts"] > 0 and 2 * b["failures"] >= b["attempts"])
            or (b["avg_hints"] or 0) >= 2  # deux indices ou plus en moyenne : la consigne n'est pas assez claire
        )

    measured = len(blockers)
    blockers = sorted(
        (b for b in blockers if difficult(b)),
        key=lambda b: (-b["stuck"], -(b["avg_tries"] or 0), -b["failures"], b["chapter_number"], b["step_number"]),
    )

    # ------------------------------------------------ questions les plus ratées
    q = select(QuestionOutcome.chapter_id, QuestionOutcome.question_id, QuestionOutcome.correct).where(
        QuestionOutcome.course_id == course.id
    )
    if since:
        q = q.where(QuestionOutcome.answered_at >= since)
    outcomes: dict[tuple[str, str], list[bool]] = defaultdict(list)
    for chapter_id, question_id, correct in session.execute(q):
        outcomes[(chapter_id, question_id)].append(correct)
    questions = []
    for (chapter_id, question_id), results in outcomes.items():
        chapter = course.chapter(chapter_id)
        question = next((x for x in chapter.quiz if x.id == question_id), None) if chapter else None
        if chapter is None or question is None:
            continue  # question retirée du cours depuis
        wrong = sum(not r for r in results)
        questions.append(
            {
                "chapter_id": chapter.id,
                "chapter_number": chapter.number,
                "question_id": question.id,
                "question": question.question,
                "answers": len(results),
                "wrong": wrong,
                "wrong_rate": round(100 * wrong / len(results)),
                "path": f"{course.id}/chapters/{chapter.id}/quiz.yaml",
            }
        )
    # Moins de 3 réponses : pas assez pour conclure, ces questions passent après les tendances solides
    questions.sort(key=lambda x: (x["answers"] < MIN_ANSWERS, -x["wrong_rate"], -x["wrong"]))

    learners = set().union(*started.values()) if started else set()
    return {
        "course_id": course.id,
        "course_title": course.title,
        "days": days,
        "learners": len(learners),
        "check_attempts": sum(len(r) for r in attempts.values()),
        "chapters": chapters,
        "blockers": blockers[:15],
        "steps_measured": measured,  # étapes avec un passage de pipeline check ou un indice demandé
        "questions": [x for x in questions if x["wrong"] > 0][:15],
    }


def _empty_blocker(course: Course, chapter, index: int, step) -> dict:
    """Une étape sans passage de pipeline check (seulement des indices demandés)."""
    return {
        "chapter_id": chapter.id,
        "chapter_number": chapter.number,
        "step_id": step.id,
        "step_number": index + 1,
        "step_title": step.title,
        "path": f"{course.id}/chapters/{chapter.id}/steps/{step.id}.md",
        "attempts": 0,
        "failures": 0,
        "learners": 0,
        "stuck": 0,
        "success_rate": 0,
        "avg_tries": None,
        "checks": [],
    }
