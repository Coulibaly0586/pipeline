"""Profil public (portfolio) : activé par l'élève, il montre seulement ce qu'il a réussi."""

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import func, select

from app.auth import CurrentUser, SessionDep
from app.certificates import Certificate, validated_chapters
from app.content.loader import get_catalog
from app.content.models import Chapter
from app.schemas import PublicBadge, PublicCertificate, PublicProfile, PublicProfileSetting, PublicProject
from app.users import User

router = APIRouter(tags=["profil public"])


@router.put("/api/me/public-profile")
def set_public_profile(body: PublicProfileSetting, user: CurrentUser, session: SessionDep) -> PublicProfileSetting:
    """Active ou désactive le profil public de l'élève connecté."""
    user.public_profile = body.public
    session.add(user)
    session.commit()
    return PublicProfileSetting(public=user.public_profile)


@router.get("/api/public/profiles/{login}")
def public_profile(login: str, session: SessionDep) -> PublicProfile:
    """Le portfolio d'un élève, s'il l'a rendu public (404 sinon, sans dire s'il existe)."""
    user = session.scalar(
        select(User)
        .where(func.lower(User.login) == login.lower(), User.public_profile.is_(True), User.suspended.is_(False))
        .order_by(User.id)
        .limit(1)
    )
    if user is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Profil introuvable")

    certificates = [
        PublicCertificate(id=str(c.id), course_id=c.course_id, course_title=c.course_title, issued_at=c.issued_at)
        for c in session.scalars(
            select(Certificate).where(Certificate.user_id == user.id).order_by(Certificate.issued_at)
        )
    ]
    projects: list[PublicProject] = []
    badges: list[PublicBadge] = []
    total = 0
    for course in get_catalog().values():
        if course.status != "available":
            continue
        done = validated_chapters(session, user.id, course)
        total += len(done)
        for chapter in course.chapters:
            if chapter.projet and chapter.id in done:
                projects.append(
                    PublicProject(
                        course_id=course.id,
                        course_title=course.title,
                        icon=course.icon,
                        chapter_id=chapter.id,
                        title=chapter.title,
                    )
                )
        for module in course.modules:
            chapters = [e for e in module.entries if isinstance(e, Chapter)]
            if chapters and all(c.id in done for c in chapters):
                badges.append(
                    PublicBadge(
                        course_id=course.id, course_title=course.title, icon=course.icon, module_title=module.title
                    )
                )
    return PublicProfile(
        login=user.login,
        name=user.name,
        avatar_url=user.avatar_url,
        member_since=user.created_at,
        validated_chapters=total,
        certificates=certificates,
        projects=projects,
        badges=badges,
    )
