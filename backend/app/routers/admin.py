"""Backoffice, partie administration : vue d'ensemble, utilisateurs et rôles,
certificats, actualités, avis des élèves et journal d'audit.

Réservé aux admins (rôle admin ou ADMIN_LOGINS). Pour tout autre compte, les
routes répondent 404 : on ne révèle pas qu'une zone d'administration existe.
Chaque action qui modifie quelque chose est inscrite au journal d'audit.
"""

import uuid
from collections import defaultdict
from datetime import UTC, datetime, timedelta
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, HTTPException, Query, Response, status
from pydantic import BaseModel
from sqlalchemy import delete, func, or_, select
from sqlalchemy.orm import Session

from app.analytics import CheckAttempt, HintReveal
from app.attempts import QuizAttempt
from app.auth import SessionDep
from app.backoffice import AdminUser, AuditEntry, ContentProposal, Role, audit, role_of
from app.certificates import Certificate
from app.config import get_settings
from app.content.loader import get_catalog
from app.exams import ExamAttempt, QuestionOutcome
from app.feedback import ChapterFeedback
from app.news import SOURCES, NewsItem, NewsSourceState, fetch_all
from app.schemas import ChapterFeedbackSummary, FeedbackComment
from app.timeutil import utcnow
from app.users import AuthSession, StepProgress, User

router = APIRouter(prefix="/api/admin", tags=["administration"])
PAGE_SIZE = 50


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


# ---------------------------------------------------------------- Vue d'ensemble


class Overview(BaseModel):
    users: int
    active_7d: int
    editors: int
    admins: int
    suspended: int
    steps_done: int
    steps_verified: int
    quiz_attempts: int
    certificates: int
    feedback: int
    news_items: int
    proposals: int
    courses: int
    chapters: int


@router.get("/overview")
def overview(_: AdminUser, session: SessionDep) -> Overview:
    since = utcnow() - timedelta(days=7)
    users = session.scalars(select(User)).all()
    active = set(session.scalars(select(StepProgress.user_id).where(StepProgress.done_at > since)))
    active |= set(session.scalars(select(QuizAttempt.user_id).where(QuizAttempt.started_at > since)))
    roles = [role_of(u) for u in users]
    count = lambda model: session.scalar(select(func.count()).select_from(model)) or 0  # noqa: E731
    catalog = get_catalog()
    return Overview(
        users=len(users),
        active_7d=len(active),
        editors=roles.count("editeur"),
        admins=roles.count("admin"),
        suspended=sum(u.suspended for u in users),
        steps_done=count(StepProgress),
        steps_verified=session.scalar(select(func.count()).where(StepProgress.verified.is_(True))) or 0,
        quiz_attempts=count(QuizAttempt),
        certificates=count(Certificate),
        feedback=count(ChapterFeedback),
        news_items=count(NewsItem),
        proposals=count(ContentProposal),
        courses=len(catalog),
        chapters=sum(len(c.chapters) for c in catalog.values()),
    )


# ---------------------------------------------------------------- Utilisateurs


class AdminUserRow(BaseModel):
    id: int
    login: str
    name: str | None
    avatar_url: str | None
    role: str
    role_locked: bool  # admin par ADMIN_GITHUB_IDS ou ADMIN_LOGINS : rôle non modifiable ici
    suspended: bool
    dev_account: bool
    created_at: datetime
    steps: int
    verified: int
    quiz_attempts: int
    certificates: int
    last_activity: datetime | None


class AdminUserPage(BaseModel):
    items: list[AdminUserRow]
    total: int
    page: int
    pages: int


class UserUpdate(BaseModel):
    role: Role | None = None
    suspended: bool | None = None


def _rows(session: Session, users: list[User]) -> list[AdminUserRow]:
    ids = [u.id for u in users]
    if not ids:
        return []

    def grouped(query) -> dict[int, int]:
        return dict(session.execute(query).all())

    steps = grouped(select(StepProgress.user_id, func.count()).where(StepProgress.user_id.in_(ids)).group_by(StepProgress.user_id))
    verified = grouped(
        select(StepProgress.user_id, func.count())
        .where(StepProgress.user_id.in_(ids), StepProgress.verified.is_(True))
        .group_by(StepProgress.user_id)
    )
    quizzes = grouped(select(QuizAttempt.user_id, func.count()).where(QuizAttempt.user_id.in_(ids)).group_by(QuizAttempt.user_id))
    certs = grouped(select(Certificate.user_id, func.count()).where(Certificate.user_id.in_(ids)).group_by(Certificate.user_id))
    last_step = dict(session.execute(select(StepProgress.user_id, func.max(StepProgress.done_at)).where(StepProgress.user_id.in_(ids)).group_by(StepProgress.user_id)).all())
    last_quiz = dict(session.execute(select(QuizAttempt.user_id, func.max(QuizAttempt.started_at)).where(QuizAttempt.user_id.in_(ids)).group_by(QuizAttempt.user_id)).all())
    settings = get_settings()
    rows = []
    for u in users:
        stamps = [d for d in (last_step.get(u.id), last_quiz.get(u.id)) if d is not None]
        rows.append(
            AdminUserRow(
                id=u.id,
                login=u.login,
                name=u.name,
                avatar_url=u.avatar_url,
                role=role_of(u),
                role_locked=settings.is_admin(u.github_id, u.login),
                suspended=u.suspended,
                dev_account=u.github_id < 0,
                created_at=u.created_at.replace(tzinfo=UTC),
                steps=steps.get(u.id, 0),
                verified=verified.get(u.id, 0),
                quiz_attempts=quizzes.get(u.id, 0),
                certificates=certs.get(u.id, 0),
                last_activity=max(stamps).replace(tzinfo=UTC) if stamps else None,
            )
        )
    return rows


@router.get("/users")
def list_users(
    _: AdminUser,
    session: SessionDep,
    q: Annotated[str | None, Query(max_length=100)] = None,
    role: Annotated[Role | None, Query()] = None,
    page: Annotated[int, Query(ge=1, le=1000)] = 1,
) -> AdminUserPage:
    query = select(User).order_by(User.created_at.desc(), User.id.desc())
    if q:
        like = f"%{q.lower()}%"
        query = query.where(or_(func.lower(User.login).like(like), func.lower(User.name).like(like)))
    users = list(session.scalars(query))
    if role:
        users = [u for u in users if role_of(u) == role]  # ADMIN_GITHUB_IDS et ADMIN_LOGINS comptent comme admin
    total = len(users)
    pages = max(1, -(-total // PAGE_SIZE))
    chunk = users[(page - 1) * PAGE_SIZE : page * PAGE_SIZE]
    return AdminUserPage(items=_rows(session, chunk), total=total, page=page, pages=pages)


def _get_user(session: Session, user_id: int) -> User:
    user = session.get(User, user_id)
    if user is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Utilisateur introuvable")
    return user


@router.get("/users/{user_id}")
def get_user(user_id: int, _: AdminUser, session: SessionDep) -> AdminUserRow:
    return _rows(session, [_get_user(session, user_id)])[0]


@router.patch("/users/{user_id}")
def update_user(user_id: int, update: UserUpdate, admin: AdminUser, session: SessionDep) -> AdminUserRow:
    user = _get_user(session, user_id)
    if user.id == admin.id:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Tu ne peux pas modifier ton propre rôle ni te suspendre")
    if get_settings().is_admin(user.github_id, user.login) and (update.role not in (None, "admin") or update.suspended):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Compte déclaré admin par la configuration du serveur : toujours admin, jamais suspendu")
    if update.role is not None and update.role != user.role:
        audit(session, admin, "user.role", user.login, before=role_of(user), after=update.role)
        user.role = update.role
    if update.suspended is not None and update.suspended != user.suspended:
        audit(session, admin, "user.suspend" if update.suspended else "user.unsuspend", user.login)
        user.suspended = update.suspended
        if update.suspended:  # déconnecte tout de suite
            session.execute(delete(AuthSession).where(AuthSession.user_id == user.id))
    session.commit()
    return _rows(session, [user])[0]


@router.delete("/users/{user_id}/progress", status_code=status.HTTP_204_NO_CONTENT)
def reset_progress(user_id: int, admin: AdminUser, session: SessionDep) -> Response:
    """Remet à zéro la progression (étapes et quiz). Les certificats déjà délivrés restent."""
    user = _get_user(session, user_id)
    steps = session.execute(delete(StepProgress).where(StepProgress.user_id == user.id)).rowcount
    quizzes = session.execute(delete(QuizAttempt).where(QuizAttempt.user_id == user.id)).rowcount
    audit(session, admin, "user.reset_progress", user.login, steps=steps, quiz_attempts=quizzes)
    session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, admin: AdminUser, session: SessionDep) -> Response:
    """Supprime le compte et toutes ses données (progression, quiz, certificats, sessions)."""
    user = _get_user(session, user_id)
    if user.id == admin.id or get_settings().is_admin(user.github_id, user.login):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Ce compte ne peut pas être supprimé d'ici")
    audit(session, admin, "user.delete", user.login, github_id=user.github_id)
    # Suppression explicite (SQLite des tests n'applique pas toujours ON DELETE CASCADE)
    for model in (StepProgress, QuizAttempt, Certificate, AuthSession, CheckAttempt, HintReveal, QuestionOutcome, ExamAttempt):
        session.execute(delete(model).where(model.user_id == user.id))
    session.delete(user)
    session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ---------------------------------------------------------------- Certificats


class AdminCertificate(BaseModel):
    id: str
    course_id: str
    course_title: str
    holder_login: str
    quiz_percent: int
    issued_at: datetime


@router.get("/certificates")
def list_certificates(_: AdminUser, session: SessionDep) -> list[AdminCertificate]:
    rows = session.execute(
        select(Certificate, User.login).join(User, User.id == Certificate.user_id).order_by(Certificate.issued_at.desc())
    ).all()
    return [
        AdminCertificate(
            id=str(c.id),
            course_id=c.course_id,
            course_title=c.course_title,
            holder_login=login,
            quiz_percent=c.quiz_percent,
            issued_at=c.issued_at.replace(tzinfo=UTC),
        )
        for c, login in rows
    ]


@router.delete("/certificates/{certificate_id}", status_code=status.HTTP_204_NO_CONTENT)
def revoke_certificate(certificate_id: uuid.UUID, admin: AdminUser, session: SessionDep) -> Response:
    """Révoque un certificat : son adresse publique ne le confirme plus."""
    cert = session.get(Certificate, certificate_id)
    if cert is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Certificat introuvable")
    holder = session.get(User, cert.user_id)
    audit(session, admin, "certificate.revoke", str(cert.id), course=cert.course_id, holder=holder.login if holder else None)
    session.delete(cert)
    session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ---------------------------------------------------------------- Actualités


class AdminNewsSource(BaseModel):
    id: str
    name: str
    url: str
    lang: str
    filtered: bool
    items: int
    hidden: int
    last_run: datetime | None
    last_status: str | None


class AdminNewsItem(BaseModel):
    id: int
    title: str
    url: str
    source: str
    published_at: datetime
    hidden: bool


@router.get("/news/sources")
def news_sources(_: AdminUser, session: SessionDep) -> list[AdminNewsSource]:
    states = {s.id: s for s in session.scalars(select(NewsSourceState))}
    totals = dict(session.execute(select(NewsItem.source, func.count()).group_by(NewsItem.source)).all())
    hidden = dict(
        session.execute(select(NewsItem.source, func.count()).where(NewsItem.hidden.is_(True)).group_by(NewsItem.source)).all()
    )
    result = []
    for source in SOURCES:
        state = states.get(source.id)
        result.append(
            AdminNewsSource(
                id=source.id,
                name=source.name,
                url=source.url,
                lang=source.lang,
                filtered=source.filtered,
                items=totals.get(source.id, 0),
                hidden=hidden.get(source.id, 0),
                last_run=state.last_run.replace(tzinfo=UTC) if state and state.last_run else None,
                last_status=state.last_status if state else None,
            )
        )
    return result


@router.get("/news/items")
def news_items(
    _: AdminUser, session: SessionDep, q: Annotated[str | None, Query(max_length=100)] = None
) -> list[AdminNewsItem]:
    query = select(NewsItem).order_by(NewsItem.published_at.desc()).limit(100)
    if q:
        query = query.where(func.lower(NewsItem.title).like(f"%{q.lower()}%"))
    return [
        AdminNewsItem(
            id=i.id, title=i.title, url=i.url, source=i.source, published_at=i.published_at.replace(tzinfo=UTC), hidden=i.hidden
        )
        for i in session.scalars(query)
    ]


class NewsItemUpdate(BaseModel):
    hidden: bool


@router.patch("/news/items/{item_id}")
def update_news_item(item_id: int, update: NewsItemUpdate, admin: AdminUser, session: SessionDep) -> AdminNewsItem:
    item = session.get(NewsItem, item_id)
    if item is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Article introuvable")
    item.hidden = update.hidden
    audit(session, admin, "news.hide" if update.hidden else "news.show", item.url[:300], title=item.title[:200])
    session.commit()
    return AdminNewsItem(
        id=item.id, title=item.title, url=item.url, source=item.source, published_at=item.published_at.replace(tzinfo=UTC), hidden=item.hidden
    )


def _fetch_news() -> None:
    from app.db import _sessionmaker

    with _sessionmaker()() as session:
        fetch_all(session)


@router.post("/news/fetch", status_code=status.HTTP_202_ACCEPTED)
def trigger_news_fetch(admin: AdminUser, session: SessionDep, tasks: BackgroundTasks) -> dict[str, str]:
    """Lance une collecte tout de suite (en arrière-plan : une minute environ)."""
    audit(session, admin, "news.fetch", "toutes les sources")
    session.commit()
    tasks.add_task(_fetch_news)
    return {"status": "collecte lancée"}


# ---------------------------------------------------------------- Journal d'audit


class AuditRow(BaseModel):
    id: int
    actor_login: str
    action: str
    target: str
    details: dict
    at: datetime


class AuditPage(BaseModel):
    items: list[AuditRow]
    total: int
    page: int
    pages: int


@router.get("/audit")
def audit_log(
    _: AdminUser,
    session: SessionDep,
    action: Annotated[str | None, Query(max_length=50)] = None,
    page: Annotated[int, Query(ge=1, le=1000)] = 1,
) -> AuditPage:
    query = select(AuditEntry)
    if action:
        query = query.where(AuditEntry.action.like(f"{action}%"))
    total = session.scalar(select(func.count()).select_from(query.subquery())) or 0
    rows = session.scalars(
        query.order_by(AuditEntry.at.desc(), AuditEntry.id.desc()).offset((page - 1) * PAGE_SIZE).limit(PAGE_SIZE)
    )
    return AuditPage(
        items=[
            AuditRow(id=r.id, actor_login=r.actor_login, action=r.action, target=r.target, details=r.details or {}, at=r.at.replace(tzinfo=UTC))
            for r in rows
        ],
        total=total,
        page=page,
        pages=max(1, -(-total // PAGE_SIZE)),
    )
