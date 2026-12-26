"""Activité (série de jours) et certificats de fin de cours."""

from datetime import date, datetime, timedelta

from fastapi.testclient import TestClient
from sqlalchemy import select

from app.attempts import QuizAttempt
from app.certificates import activity
from app.content.loader import get_catalog
from app.db import _sessionmaker
from app.users import StepProgress, User

from tests.conftest import login

COURSE = "cicd-github-actions"


def _user_id(session, name: str) -> int:
    return session.scalar(select(User.id).where(User.login == name))


def _complete(name: str, *, verified: bool = True, quiz_ratio: float = 1.0, skip_last: bool = False) -> None:
    """Remplit la base comme si l'élève avait fait tout le cours."""
    course = get_catalog()[COURSE]
    chapters = course.chapters[:-1] if skip_last else course.chapters
    with _sessionmaker()() as session:
        uid = _user_id(session, name)
        for chapter in chapters:
            for step in chapter.steps:
                session.add(
                    StepProgress(
                        user_id=uid, course_id=COURSE, chapter_id=chapter.id, step_id=step.id, verified=verified
                    )
                )
            attempt = QuizAttempt(
                user_id=uid, course_id=COURSE, chapter_id=chapter.id, max_score=chapter.quiz_points
            )
            attempt.finish("submitted", round(chapter.quiz_points * quiz_ratio))
            session.add(attempt)
        session.commit()


def _status(client: TestClient, headers: dict) -> dict:
    statuses = client.get("/api/me/certificates", headers=headers).json()
    return next(s for s in statuses if s["course_id"] == COURSE)


def test_certificat_delivre_pour_un_cours_valide_puis_verifiable(client: TestClient):
    name = "certifie-ok"
    headers = login(client, name)
    assert _status(client, headers)["eligible"] is False
    assert client.post(f"/api/me/certificates/{COURSE}", headers=headers).status_code == 409

    _complete(name)
    state = _status(client, headers)
    assert state["eligible"] is True and state["validated"] == state["total"] == 7  # 6 chapitres + le projet final

    issued = client.post(f"/api/me/certificates/{COURSE}", headers=headers)
    assert issued.status_code == 201
    cert = issued.json()
    assert cert["holder_login"] == name and cert["chapters"] == 7 and cert["quiz_percent"] == 100

    # Une seule fois : le même certificat est renvoyé
    again = client.post(f"/api/me/certificates/{COURSE}", headers=headers).json()
    assert again["id"] == cert["id"]
    assert _status(client, headers)["certificate_id"] == cert["id"]

    # Vérification publique, sans être connecté
    public = client.get(f"/api/certificates/{cert['id']}")
    assert public.status_code == 200 and public.json()["course_title"] == cert["course_title"]


def test_pas_de_certificat_sans_pipeline_check_ni_70_pourcent(client: TestClient):
    coche = "certifie-coche"
    headers = login(client, coche)
    _complete(coche, verified=False)  # étapes seulement cochées
    assert _status(client, headers)["eligible"] is False

    faible = "certifie-faible"
    headers = login(client, faible)
    _complete(faible, quiz_ratio=0.5)  # quiz sous les 70 %
    # Seul le projet final (sans quiz, validé par ses vérifications) passe
    assert _status(client, headers)["validated"] == 1

    partiel = "certifie-partiel"
    headers = login(client, partiel)
    _complete(partiel, skip_last=True)
    state = _status(client, headers)
    assert state["validated"] == 6 and state["eligible"] is False  # tout sauf le projet final
    assert client.post(f"/api/me/certificates/{COURSE}", headers=headers).status_code == 409


def test_certificat_inconnu(client: TestClient):
    assert client.get("/api/certificates/pas-un-uuid").status_code == 404
    assert client.get("/api/certificates/00000000-0000-4000-8000-000000000000").status_code == 404
    assert client.get("/api/me/certificates").status_code == 401


def test_serie_de_jours_heure_de_paris(client: TestClient):
    name = "serie"
    login(client, name)
    today = date(2026, 12, 20)
    with _sessionmaker()() as session:
        uid = _user_id(session, name)
        # 23 h 30 UTC le 18 = 00 h 30 le 19 à Paris : compte pour le 19
        stamps = [datetime(2026, 12, 18, 23, 30), datetime(2026, 12, 18, 10, 0), datetime(2026, 12, 20, 9, 0)]
        stamps += [datetime(2026, 12, 10, 12, 0) + timedelta(days=i) for i in range(4)]  # 10 au 13
        for i, stamp in enumerate(stamps):
            session.add(
                StepProgress(user_id=uid, course_id=COURSE, chapter_id="x", step_id=f"s{i}", done_at=stamp)
            )
        session.commit()
        result = activity(session, uid, today=today)
    assert result["streak"] == 3  # 18, 19, 20
    assert result["best_streak"] == 4  # 10 au 13
    assert result["active_days"] == 7
    assert "2026-12-19" in result["days"]

    # La journée n'est pas finie : une série qui s'arrête hier compte encore
    with _sessionmaker()() as session:
        assert activity(session, uid, today=date(2026, 12, 21))["streak"] == 3
        assert activity(session, uid, today=date(2026, 12, 22))["streak"] == 0


def test_activite_api(client: TestClient, auth):
    body = client.get("/api/me/activity", headers=auth).json()
    assert body["streak"] == 0 and body["days"] == []
