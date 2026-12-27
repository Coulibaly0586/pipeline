"""Profil public (portfolio) : désactivé par défaut, il ne montre que ce que l'élève a réussi."""

from fastapi.testclient import TestClient
from sqlalchemy import select

from app.attempts import QuizAttempt
from app.content.loader import get_catalog
from app.db import _sessionmaker
from app.users import StepProgress, User

from tests.conftest import login

COURSE = "cicd-github-actions"


def _complete(name: str) -> None:
    """Remplit la base comme si l'élève avait fait tout le cours (projet final compris)."""
    course = get_catalog()[COURSE]
    with _sessionmaker()() as session:
        uid = session.scalar(select(User.id).where(User.login == name))
        for chapter in course.chapters:
            for step in chapter.steps:
                session.add(
                    StepProgress(user_id=uid, course_id=COURSE, chapter_id=chapter.id, step_id=step.id, verified=True)
                )
            attempt = QuizAttempt(user_id=uid, course_id=COURSE, chapter_id=chapter.id, max_score=chapter.quiz_points)
            attempt.finish("submitted", chapter.quiz_points)
            session.add(attempt)
        session.commit()


def test_profil_prive_par_defaut(client: TestClient):
    headers = login(client, "portfolio-prive")
    assert client.get("/api/me", headers=headers).json()["public_profile"] is False
    assert client.get("/api/public/profiles/portfolio-prive").status_code == 404


def test_profil_public_montre_certificats_projets_et_badges(client: TestClient):
    name = "portfolio-public"
    headers = login(client, name)
    assert client.put("/api/me/public-profile", json={"public": True}, headers=headers).json() == {"public": True}
    assert client.get("/api/me", headers=headers).json()["public_profile"] is True

    vide = client.get(f"/api/public/profiles/{name}").json()
    assert vide["login"] == name and vide["certificates"] == [] and vide["projects"] == []

    _complete(name)
    assert client.post(f"/api/me/certificates/{COURSE}", headers=headers).status_code == 201
    profil = client.get(f"/api/public/profiles/{name.upper()}").json()  # le pseudo, sans tenir compte de la casse
    assert [c["course_id"] for c in profil["certificates"]] == [COURSE]
    assert [(p["course_id"], p["chapter_id"]) for p in profil["projects"]] == [(COURSE, "07-projet-final")]
    assert len(profil["badges"]) == len(get_catalog()[COURSE].modules)
    assert profil["validated_chapters"] == len(get_catalog()[COURSE].chapters)

    # Désactivé : la page disparaît, sans dire que le compte existe
    client.put("/api/me/public-profile", json={"public": False}, headers=headers)
    assert client.get(f"/api/public/profiles/{name}").status_code == 404


def test_reglage_reserve_a_l_eleve_connecte(client: TestClient):
    assert client.put("/api/me/public-profile", json={"public": True}).status_code == 401


def test_corrige_du_projet_seulement_une_fois_valide(client: TestClient):
    name = "corrige-eleve"
    headers = login(client, name)
    url = f"/api/me/corriges/{COURSE}/07-projet-final"
    assert client.get(url).status_code == 401
    assert client.get(url, headers=headers).status_code == 403
    assert client.get(f"/api/me/corriges/{COURSE}/01-premier-pipeline", headers=headers).status_code == 404
    _complete(name)
    corrige = client.get(url, headers=headers).json()["markdown"]
    assert "## Les choix importants" in corrige and ".github/workflows/ci.yml" in corrige


def test_corriges_a_jour_avec_le_banc():
    """Les corrigés sont générés depuis les solutions de référence du banc : ils ne doivent pas s'en écarter."""
    import subprocess
    import sys
    from pathlib import Path

    repo = Path(__file__).resolve().parents[2]
    result = subprocess.run([sys.executable, str(repo / "bench" / "corriges.py"), "--check"], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
