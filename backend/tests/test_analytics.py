"""Analyse pédagogique : passages de pipeline check, entonnoir, étapes bloquantes, questions ratées."""

from fastapi.testclient import TestClient
from sqlalchemy import select

from app.analytics import CheckAttempt
from app.config import get_settings
from app.content.loader import get_catalog
from app.db import _sessionmaker
from app.exams import QuestionOutcome
from app.users import StepProgress, User
from tests.conftest import login

COURSE = "terraform-iac"  # un cours que les autres tests ne remplissent pas


def _uid(session, name: str) -> int:
    return session.scalar(select(User.id).where(User.login == name))


def test_chaque_pipeline_check_est_enregistre_sans_la_sortie(client: TestClient):
    headers = login(client, "analyse-cli")
    chapter = get_catalog()[COURSE].chapters[0]
    step = chapter.steps[0]
    # Aucun résultat : toutes les vérifications échouent
    body = {"course_id": COURSE, "chapter_id": chapter.id, "step_id": step.id, "results": []}
    assert client.post("/api/cli/verify", json=body, headers=headers).json()["passed"] is False
    with _sessionmaker()() as session:
        row = session.scalars(
            select(CheckAttempt).where(CheckAttempt.user_id == _uid(session, "analyse-cli"))
        ).one()
        assert row.passed is False and row.step_id == step.id
        assert row.failed_checks == list(range(len(step.checks)))
        assert not hasattr(row, "stdout")  # la sortie des commandes n'est jamais gardée


def test_entonnoir_blocages_et_questions(client: TestClient, monkeypatch):
    monkeypatch.setattr(get_settings(), "admin_logins", "chef-analyse")
    admin = login(client, "chef-analyse")
    course = get_catalog()[COURSE]
    first, second = course.chapters[0], course.chapters[1]
    step = first.steps[1]
    question = first.quiz[0]

    names = [f"analyse-eleve-{i}" for i in range(3)]
    for name in names:
        login(client, name)
    with _sessionmaker()() as session:
        ids = [_uid(session, n) for n in names]
        # Les trois commencent le chapitre 1 ; un seul fait toutes ses étapes
        for uid in ids:
            session.add(StepProgress(user_id=uid, course_id=COURSE, chapter_id=first.id, step_id=first.steps[0].id))
        session.add(StepProgress(user_id=ids[0], course_id=COURSE, chapter_id=first.id, step_id=step.id))
        # Élève 0 : échoue puis réussit (2 essais) ; élèves 1 et 2 : bloqués
        session.add(CheckAttempt(user_id=ids[0], course_id=COURSE, chapter_id=first.id, step_id=step.id, passed=False, failed_checks=[0]))
        session.add(CheckAttempt(user_id=ids[0], course_id=COURSE, chapter_id=first.id, step_id=step.id, passed=True, failed_checks=[]))
        for uid in ids[1:]:
            session.add(CheckAttempt(user_id=uid, course_id=COURSE, chapter_id=first.id, step_id=step.id, passed=False, failed_checks=[0]))
        # Une question ratée 2 fois sur 3
        for uid, correct in zip(ids, (True, False, False), strict=True):
            session.add(QuestionOutcome(user_id=uid, course_id=COURSE, chapter_id=first.id, question_id=question.id, correct=correct, source="quiz"))
        session.commit()

    data = client.get("/api/admin/analytics", params={"course_id": COURSE}, headers=admin).json()
    funnel = {c["id"]: c for c in data["chapters"]}
    assert funnel[first.id]["started"] >= 3
    assert funnel[second.id]["started"] == 0

    blocker = next(b for b in data["blockers"] if b["step_id"] == step.id)
    assert blocker["learners"] == 3 and blocker["stuck"] == 2 and blocker["failures"] == 3
    assert blocker["success_rate"] == 33 and blocker["avg_tries"] == 2.0
    assert blocker["checks"][0] == {"name": step.checks[0].name, "failures": 3}
    assert blocker["path"] == f"{COURSE}/chapters/{first.id}/steps/{step.id}.md"
    assert data["blockers"][0]["stuck"] >= blocker["stuck"]  # les plus bloquantes d'abord

    missed = next(q for q in data["questions"] if q["question_id"] == question.id)
    assert missed["wrong"] == 2 and missed["wrong_rate"] == 67 and missed["question"] == question.question
    assert any(c["id"] == "docker-dca" for c in data["courses"])


def test_analyse_reservee_a_l_equipe(client: TestClient, auth):
    assert client.get("/api/admin/analytics").status_code == 401
    assert client.get("/api/admin/analytics", headers=auth).status_code == 404


def test_cours_inconnu_et_periode(client: TestClient, monkeypatch):
    monkeypatch.setattr(get_settings(), "admin_logins", "chef-analyse")
    admin = login(client, "chef-analyse")
    assert client.get("/api/admin/analytics", params={"course_id": "nexiste-pas"}, headers=admin).status_code == 404
    assert client.get("/api/admin/analytics", params={"course_id": COURSE, "days": 0}, headers=admin).status_code == 422
    assert client.get("/api/admin/analytics", params={"course_id": COURSE, "days": 30}, headers=admin).json()["days"] == 30


def test_indices_reveles_un_par_un_et_mesures(client: TestClient, monkeypatch):
    from app.analytics import HintReveal

    course = get_catalog()["kubernetes-cka"]
    chapter = course.chapters[1]
    step = next(s for s in chapter.steps if len(s.hints) >= 2)
    body = {"course_id": course.id, "chapter_id": chapter.id, "step_id": step.id}

    assert client.post("/api/me/progress/hints", json=body | {"level": 1}).status_code == 401
    eleve = login(client, "indices-eleve")
    # Révéler l'indice 2 enregistre aussi le 1 ; recommencer ne crée pas de doublon
    assert client.post("/api/me/progress/hints", json=body | {"level": 2}, headers=eleve).status_code == 204
    assert client.post("/api/me/progress/hints", json=body | {"level": 1}, headers=eleve).status_code == 204
    assert client.post("/api/me/progress/hints", json=body | {"level": len(step.hints) + 1}, headers=eleve).status_code == 404
    with _sessionmaker()() as session:
        levels = sorted(
            session.scalars(select(HintReveal.level).where(HintReveal.user_id == _uid(session, "indices-eleve")))
        )
    assert levels == [1, 2]

    # Deux indices en moyenne, sans passage de pipeline check : l'étape est signalée
    monkeypatch.setattr(get_settings(), "admin_logins", "chef-analyse")
    admin = login(client, "chef-analyse")
    data = client.get("/api/admin/analytics", params={"course_id": course.id}, headers=admin).json()
    blocker = next(b for b in data["blockers"] if b["step_id"] == step.id)
    assert blocker["hint_learners"] == 1 and blocker["avg_hints"] == 2.0 and blocker["hint_count"] == len(step.hints)
    assert blocker["attempts"] == 0


def test_indice_deja_enregistre_par_une_requete_concurrente():
    """Le niveau 1 a été inséré entre la lecture et l'écriture : le niveau 2 est quand même gardé."""
    from app.analytics import HintReveal, record_hint_reveal

    course = get_catalog()["kubernetes-cka"]
    chapter = course.chapters[1]
    step = next(s for s in chapter.steps if len(s.hints) >= 2)
    with _sessionmaker()() as session:
        from app.users import User

        user = User(github_id=-987654321, login="indices-concurrence")
        session.add(user)
        session.commit()
        original = session.scalars

        def stale(statement, *args, **kwargs):  # simule une lecture faite avant l'insertion concurrente
            if "hint_reveals" in str(statement):
                return iter(())
            return original(statement, *args, **kwargs)

        session.add(HintReveal(user_id=user.id, course_id=course.id, chapter_id=chapter.id, step_id=step.id, level=1, source="cli"))
        session.commit()
        session.scalars = stale
        assert record_hint_reveal(session, user.id, course.id, chapter.id, step.id, 2, "site")
        session.scalars = original
        rows = sorted(session.execute(select(HintReveal.level, HintReveal.source).where(HintReveal.user_id == user.id)).all())
    assert [tuple(r) for r in rows] == [(1, "cli"), (2, "site")]
