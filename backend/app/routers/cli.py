"""Points d'entrée de la CLI `pipeline` (relayés par Next.js sous /api/cli/*)."""

from pathlib import Path

from fastapi import APIRouter, HTTPException, Response, status
from sqlalchemy import func, select

from app.analytics import CheckAttempt, record_hint_reveal
from app.attempts import QuizAttempt
from app.auth import CurrentUser, SessionDep, create_session
from app.checks import evaluate
from app.content.loader import get_catalog
from app.content.models import Chapter, Course
from app.schemas import (
    CheckVerdict,
    CliChapter,
    CliChapterStatus,
    CliCheck,
    CliNext,
    CliStatus,
    CliStep,
    CliStepStatus,
    HintRevealIn,
    VerifyRequest,
    VerifyResult,
)
from app.users import StepProgress
from app.observability import STEP_CHECKS

router = APIRouter(prefix="/api/cli", tags=["cli"])

# Le script de la CLI : /app/cli/ dans l'image Docker, <dépôt>/cli/ en local
_HERE = Path(__file__).resolve()
_CLI_SCRIPT = next(
    (p for p in (_HERE.parents[2] / "cli" / "pipeline.py", _HERE.parents[3] / "cli" / "pipeline.py") if p.is_file()),
    _HERE.parents[3] / "cli" / "pipeline.py",
)


def _find(course_id: str, chapter: str) -> tuple[Course, Chapter]:
    course = get_catalog().get(course_id)
    if course is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"Cours inconnu : {course_id}")
    # L'élève tape le numéro affiché sur le site (13) ou l'identifiant complet
    # (comparaison numérique : « 0 », « 00 » et « 13 » doivent tous fonctionner)
    number = int(chapter) if chapter.isdigit() else None
    found = next((c for c in course.chapters if c.id == chapter or c.number == number), None)
    if found is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"Chapitre inconnu ou pas encore disponible : {chapter}")
    return course, found


@router.get("/download", response_class=Response)
def download_cli() -> Response:
    """Le script `pipeline`, à installer avec curl sur la VM de l'élève."""
    return Response(_CLI_SCRIPT.read_text(encoding="utf-8"), media_type="text/x-python")


@router.get("/whoami")
def whoami(user: CurrentUser) -> dict[str, str]:
    return {"login": user.login}


@router.post("/token")
def create_cli_token(user: CurrentUser, session: SessionDep) -> dict[str, str]:
    """Jeton dédié à la CLI, généré depuis la page profil."""
    return {"token": create_session(session, user)}


@router.get("/chapters/{course_id}/{chapter}")
def get_chapter_checks(course_id: str, chapter: str, _: CurrentUser) -> CliChapter:
    course, found = _find(course_id, chapter)
    return CliChapter(
        course_id=course.id,
        chapter_id=found.id,
        number=found.number,
        title=found.title,
        workdir=course.workdir,
        steps=[
            CliStep(
                index=i,
                id=step.id,
                title=step.title,
                points=step.points,
                checks=[CliCheck(index=j, name=c.name, run=c.run) for j, c in enumerate(step.checks)],
                hints=step.hints,
            )
            for i, step in enumerate(found.steps, start=1)
        ],
    )


@router.post("/hints", status_code=status.HTTP_204_NO_CONTENT)
def cli_reveal_hint(reveal: HintRevealIn, user: CurrentUser, session: SessionDep) -> Response:
    """`pipeline hint` : indice révélé dans le terminal (mesuré comme sur le site)."""
    if not record_hint_reveal(session, user.id, reveal.course_id, reveal.chapter_id, reveal.step_id, reveal.level, "cli"):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Indice introuvable")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/status/{course_id}")
def course_status(course_id: str, user: CurrentUser, session: SessionDep) -> CliStatus:
    """Progression d'un cours pour `pipeline status` et `pipeline next`.

    Seules les étapes validées par `pipeline check` comptent ici : cocher
    « étape faite » sur le site ne remplace pas la vérification."""
    course = get_catalog().get(course_id)
    if course is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"Cours inconnu : {course_id}")
    verified = set(
        session.execute(
            select(StepProgress.chapter_id, StepProgress.step_id).where(
                StepProgress.user_id == user.id,
                StepProgress.course_id == course_id,
                StepProgress.verified.is_(True),
            )
        ).all()
    )
    best = dict(
        session.execute(
            select(QuizAttempt.chapter_id, func.max(QuizAttempt.score))
            .where(
                QuizAttempt.user_id == user.id,
                QuizAttempt.course_id == course_id,
                QuizAttempt.status == "submitted",
            )
            .group_by(QuizAttempt.chapter_id)
        ).all()
    )

    chapters: list[CliChapterStatus] = []
    upcoming: CliNext | None = None
    for chapter in course.chapters:
        steps = [
            CliStepStatus(index=i, id=s.id, title=s.title, points=s.points, verified=(chapter.id, s.id) in verified)
            for i, s in enumerate(chapter.steps, start=1)
        ]
        chapters.append(
            CliChapterStatus(
                number=chapter.number,
                id=chapter.id,
                title=chapter.title,
                steps=steps,
                quiz_best=best.get(chapter.id),
                quiz_points=chapter.quiz_points,
            )
        )
        todo = next((s for s in steps if not s.verified), None)
        if upcoming is None and todo is not None:
            upcoming = CliNext(
                chapter_number=chapter.number,
                chapter_id=chapter.id,
                chapter_title=chapter.title,
                step_index=todo.index,
                step_id=todo.id,
                step_title=todo.title,
            )
    return CliStatus(course_id=course.id, title=course.title, chapters=chapters, next=upcoming)


@router.post("/verify")
def verify_step(request: VerifyRequest, user: CurrentUser, session: SessionDep) -> VerifyResult:
    _, chapter = _find(request.course_id, request.chapter_id)
    step = next((s for s in chapter.steps if s.id == request.step_id), None)
    if step is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Étape introuvable")

    runs = {run.index: run for run in request.results}
    verdicts = []
    for index, check in enumerate(step.checks):
        run = runs.get(index)
        passed = run is not None and evaluate(check.expect, run.exit_code, run.stdout)
        verdicts.append(CheckVerdict(name=check.name, passed=passed))
    passed = all(v.passed for v in verdicts)
    STEP_CHECKS.labels(request.course_id, chapter.id, "validee" if passed else "refusee").inc()
    # Analyse pédagogique : le verdict et les vérifications ratées, jamais la sortie des commandes
    session.add(
        CheckAttempt(
            user_id=user.id,
            course_id=request.course_id,
            chapter_id=chapter.id,
            step_id=step.id,
            passed=passed,
            failed_checks=[i for i, v in enumerate(verdicts) if not v.passed],
        )
    )

    if passed:
        row = session.scalar(
            select(StepProgress).where(
                StepProgress.user_id == user.id,
                StepProgress.course_id == request.course_id,
                StepProgress.chapter_id == chapter.id,
                StepProgress.step_id == step.id,
            )
        )
        if row is None:
            session.add(
                StepProgress(
                    user_id=user.id,
                    course_id=request.course_id,
                    chapter_id=chapter.id,
                    step_id=step.id,
                    verified=True,
                )
            )
        else:
            row.verified = True
    session.commit()

    return VerifyResult(
        passed=passed,
        points=step.points if passed else 0,
        checks=verdicts,
        hints=[] if passed else step.hints,
    )
