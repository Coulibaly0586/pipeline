"""Révision espacée : calendrier (unitaire) et parcours complet par l'API."""

from datetime import datetime, timedelta

from fastapi.testclient import TestClient
from sqlalchemy import select

from app.content.loader import get_catalog
from app.db import _sessionmaker
from app.exams import QuestionOutcome
from app.spaced import INTERVALS, schedule

T0 = datetime(2026, 1, 1, 9, 0)
DAY = timedelta(days=1)


def test_jamais_ratee_n_entre_pas_en_revision():
    assert schedule([]) is None
    assert schedule([(T0, True), (T0 + DAY, True)]) is None


def test_erreur_puis_intervalles_1_3_7_21_jours_puis_maitrisee():
    history = [(T0, False)]
    plan = schedule(history)
    assert plan.streak == 0 and plan.due_at == T0 and plan.is_due(T0)

    moment = T0
    for n, interval in enumerate(INTERVALS, start=1):
        history.append((moment, True))
        plan = schedule(history)
        assert plan.streak == n and plan.due_at == moment + interval
        assert not plan.is_due(moment + interval - timedelta(minutes=1)) and plan.is_due(moment + interval)
        moment += interval
    history.append((moment, True))
    plan = schedule(history)
    assert plan.mastered and not plan.is_due(moment + 365 * DAY)


def test_bonne_reponse_avant_echeance_ne_compte_pas():
    plan = schedule([(T0, False), (T0, True), (T0 + timedelta(hours=2), True), (T0 + timedelta(hours=3), True)])
    assert plan.streak == 1 and plan.due_at == T0 + INTERVALS[0]


def test_une_erreur_remet_au_debut_meme_maitrisee():
    history = [(T0, False)] + [(T0 + i * 30 * DAY, True) for i in range(5)]
    assert schedule(history).mastered
    plan = schedule(history + [(T0 + 200 * DAY, False)])
    assert plan.streak == 0 and plan.is_due(T0 + 200 * DAY)


def _age(login_header: dict, client: TestClient, days: float) -> None:
    """Recule toutes les réponses de l'élève dans le temps (simule l'attente)."""
    user_id = client.get("/api/me", headers=login_header).json()["user"]["id"]
    with _sessionmaker()() as session:  # en Python : SQLite stocke mal l'arithmétique de dates en SQL
        for row in session.scalars(select(QuestionOutcome).where(QuestionOutcome.user_id == user_id)):
            row.answered_at -= timedelta(days=days)
        session.commit()


def test_parcours_revision_espacee(client: TestClient, auth: dict):
    chapter = get_catalog()["docker-dca"].chapter("32-compose-syntaxe")
    start = client.post(f"/api/courses/docker-dca/chapters/{chapter.id}/quiz/start", headers=auth).json()
    question = next(q for q in chapter.quiz if q.id == start["questions"][0]["id"])
    wrong = [i for i in range(len(question.choices)) if i not in question.answer][:1]
    answers = {q["id"]: (wrong if q["id"] == question.id else sorted(next(x for x in chapter.quiz if x.id == q["id"]).answer))
               for q in start["questions"]}
    client.post(f"/api/quiz-attempts/{start['attempt_id']}/submit", json={"answers": answers}, headers=auth)

    summary = client.get("/api/me/revision/summary", headers=auth).json()
    assert summary == {"due": 1, "scheduled": 0, "mastered": 0, "next_due_at": None, "due_tomorrow": 0}
    [item] = client.get("/api/me/revision", headers=auth).json()
    assert item["question"]["id"] == question.id and item["streak"] == 0

    body = {"course_id": "docker-dca", "chapter_id": chapter.id, "question_id": question.id}
    for n, interval in enumerate(INTERVALS, start=1):
        feedback = client.post("/api/me/revision/answer", json=body | {"answer": sorted(question.answer)},
                               headers=auth).json()
        assert feedback["correct"] and feedback["streak"] == n and not feedback["mastered"]
        assert feedback["next_review_at"] is not None
        # Plus rien à revoir aujourd'hui : la question revient à l'échéance
        assert client.get("/api/me/revision", headers=auth).json() == []
        summary = client.get("/api/me/revision/summary", headers=auth).json()
        assert summary["due"] == 0 and summary["scheduled"] == 1
        assert summary["due_tomorrow"] == (1 if interval <= DAY else 0)
        _age(auth, client, interval.days)
        assert len(client.get("/api/me/revision", headers=auth).json()) == 1

    feedback = client.post("/api/me/revision/answer", json=body | {"answer": sorted(question.answer)},
                           headers=auth).json()
    assert feedback["mastered"] and feedback["next_review_at"] is None
    summary = client.get("/api/me/revision/summary", headers=auth).json()
    assert summary["mastered"] == 1 and summary["due"] == 0 and summary["scheduled"] == 0

    # Une erreur plus tard (au quiz ou à l'examen) la remet en révision
    feedback = client.post("/api/me/revision/answer", json=body | {"answer": wrong}, headers=auth).json()
    assert not feedback["correct"] and feedback["streak"] == 0
    assert client.get("/api/me/revision/summary", headers=auth).json()["due"] == 1
    with _sessionmaker()() as session:
        assert session.scalar(select(QuestionOutcome.source).order_by(QuestionOutcome.id.desc())) == "revision"
