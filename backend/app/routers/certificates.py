"""Activité de l'élève, certificats de fin de cours et leur vérification publique."""

import uuid

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.auth import CurrentUser, SessionDep
from app.certificates import Certificate, activity, course_status, validated_chapters
from app.content.loader import get_catalog
from app.schemas import ActivityOut, CertificateOut, CourseCertificateStatus
from app.users import User

router = APIRouter(tags=["certificats"])


def _out(cert: Certificate, user: User) -> CertificateOut:
    return CertificateOut(
        id=str(cert.id),
        course_id=cert.course_id,
        course_title=cert.course_title,
        holder_name=user.name or user.login,
        holder_login=user.login,
        chapters=cert.chapters,
        hours=cert.hours,
        quiz_percent=cert.quiz_percent,
        issued_at=cert.issued_at,
    )


@router.get("/api/me/activity")
def my_activity(user: CurrentUser, session: SessionDep) -> ActivityOut:
    return ActivityOut(**activity(session, user.id))


@router.get("/api/me/certificates")
def my_certificates(user: CurrentUser, session: SessionDep) -> list[CourseCertificateStatus]:
    """Pour chaque cours disponible : où en est l'élève, et son certificat s'il l'a obtenu."""
    issued = {c.course_id: c for c in session.scalars(select(Certificate).where(Certificate.user_id == user.id))}
    result = []
    for course in get_catalog().values():
        if course.status != "available":
            continue
        state = course_status(session, user.id, course)
        cert = issued.get(course.id)
        result.append(
            CourseCertificateStatus(
                course_id=course.id,
                course_title=course.title,
                validated=state["validated"],
                total=state["total"],
                eligible=state["eligible"],
                certificate_id=str(cert.id) if cert else None,
                issued_at=cert.issued_at if cert else None,
            )
        )
    return result


@router.post("/api/me/certificates/{course_id}", status_code=status.HTTP_201_CREATED)
def issue_certificate(course_id: str, user: CurrentUser, session: SessionDep) -> CertificateOut:
    """Délivre le certificat d'un cours validé (une seule fois : le même est renvoyé ensuite)."""
    course = get_catalog().get(course_id)
    if course is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Cours introuvable")
    existing = session.scalar(
        select(Certificate).where(Certificate.user_id == user.id, Certificate.course_id == course_id)
    )
    if existing:
        return _out(existing, user)
    state = course_status(session, user.id, course)
    if not state["eligible"]:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            f"Cours pas encore validé : {state['validated']}/{state['total']} chapitres",
        )
    cert = Certificate(
        user_id=user.id,
        course_id=course.id,
        course_title=course.title,
        chapters=state["total"],
        hours=round(sum(c.duration_minutes for c in course.chapters) / 60, 1),
        quiz_percent=state["quiz_percent"],
    )
    session.add(cert)
    session.commit()
    return _out(cert, user)


@router.get("/api/certificates/{certificate_id}")
def verify_certificate(certificate_id: str, session: SessionDep) -> CertificateOut:
    """Vérification publique : n'importe qui peut confirmer qu'un certificat est authentique."""
    try:
        key = uuid.UUID(certificate_id)
    except ValueError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Certificat introuvable") from None
    cert = session.get(Certificate, key)
    user = session.get(User, cert.user_id) if cert else None
    if cert is None or user is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Certificat introuvable")
    return _out(cert, user)


@router.get("/api/me/corriges/{course_id}/{chapter_id}")
def corrige(course_id: str, chapter_id: str, user: CurrentUser, session: SessionDep) -> dict[str, str]:
    """Le corrigé d'un projet final, seulement une fois ce projet validé par l'élève."""
    course = get_catalog().get(course_id)
    chapter = course.chapter(chapter_id) if course else None
    if course is None or chapter is None or chapter.corrige is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Corrigé introuvable")
    if chapter.id not in validated_chapters(session, user.id, course):
        quoi = "Le débrief s'ouvre une fois le jalon validé" if course.kind == "mission" else "Le corrigé s'ouvre une fois le projet validé"
        raise HTTPException(status.HTTP_403_FORBIDDEN, quoi)
    return {"markdown": chapter.corrige}
