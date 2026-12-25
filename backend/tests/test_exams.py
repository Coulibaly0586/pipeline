import uuid
from datetime import timedelta

from fastapi.testclient import TestClient

from app.content.loader import get_catalog
from app.db import _sessionmaker
from app.exams import ExamAttempt

EXAM = "/api/courses/docker-dca/exam"


def _answers_for(refs: list[str], right: bool = True) -> dict[str, list[int]]:
    course = get_catalog()["docker-dca"]
    answers = {}
    for ref in refs:
        chapter_id, question_id = ref.split("/")
        question = next(q for q in course.chapter(chapter_id).quiz if q.id == question_id)
        good = sorted(question.answer)
        bad = [i for i in range(len(question.choices)) if i not in good][:1]
        answers[ref] = good if right else bad
    return answers


def _start(client: TestClient, auth: dict, fmt: str = "entrainement") -> dict:
    response = client.post(f"{EXAM}/start", json={"format": fmt}, headers=auth)
    assert response.status_code == 200, response.text
    return response.json()


def test_exam_info_is_public_and_hides_history_without_account(client: TestClient) -> None:
    info = client.get(EXAM).json()
    assert {f["id"] for f in info["formats"]} == {"complet", "entrainement"}
    assert info["question_pool"] >= 200
    assert info["attempts_left"] is None and info["history"] == []
    assert client.post(f"{EXAM}/start", json={"format": "complet"}).status_code == 401
    assert client.get("/api/courses/inconnu/exam").status_code == 404


def test_exam_draws_random_questions_without_answers(client: TestClient, auth: dict) -> None:
    exam = _start(client, auth, "complet")
    refs = [q["id"] for q in exam["questions"]]
    assert len(refs) == 55 == len(set(refs)) == exam["max_score"]
    assert all("/" in ref for ref in refs) and all(q["points"] == 1 for q in exam["questions"])
    assert 85 * 60 <= exam["seconds_left"] <= 90 * 60
    assert exam["deadline"].endswith(("Z", "+00:00"))
    assert "answer" not in str(exam["questions"]) and "explanation" not in str(exam["questions"])


def test_perfect_exam_passes_with_a_score_per_module(client: TestClient, auth: dict) -> None:
    exam = _start(client, auth)
    refs = [q["id"] for q in exam["questions"]]
    result = client.post(f"/api/exam-attempts/{exam['attempt_id']}/submit", json={"answers": _answers_for(refs)},
                         headers=auth).json()
    assert result["status"] == "submitted" and result["score"] == 20 and result["percent"] == 100
    assert result["passed"] is True
    assert sum(m["total"] for m in result["modules"]) == 20
    assert len(result["results"]) == 20 and all("explanation" in r for r in result["results"])
    # Une tentative terminée ne change plus
    again = client.post(f"/api/exam-attempts/{exam['attempt_id']}/submit", json={"answers": {}}, headers=auth)
    assert again.status_code == 409


def test_wrong_exam_fails_and_feeds_the_revision(client: TestClient, auth: dict) -> None:
    exam = _start(client, auth)
    refs = [q["id"] for q in exam["questions"]]
    result = client.post(f"/api/exam-attempts/{exam['attempt_id']}/submit",
                         json={"answers": _answers_for(refs, right=False)}, headers=auth).json()
    assert result["score"] == 0 and result["passed"] is False

    revision = client.get("/api/me/revision", headers=auth).json()
    assert {f"{r['chapter_id']}/{r['question']['id']}" for r in revision} == set(refs)
    assert "answer" not in str(revision[0]["question"])

    # Une bonne réponse en révision fait sortir la question de la liste
    first = revision[0]
    ref = f"{first['chapter_id']}/{first['question']['id']}"
    feedback = client.post("/api/me/revision/answer", headers=auth, json={
        "course_id": "docker-dca", "chapter_id": first["chapter_id"],
        "question_id": first["question"]["id"], "answer": _answers_for([ref])[ref],
    }).json()
    assert feedback["correct"] is True and feedback["explanation"]
    assert len(client.get("/api/me/revision", headers=auth).json()) == len(refs) - 1


def test_revision_never_reveals_unseen_questions(client: TestClient, auth: dict) -> None:
    real = get_catalog()["docker-dca"].chapter("13-multi-stage-build").quiz[0]  # une vraie question
    response = client.post("/api/me/revision/answer", headers=auth, json={
        "course_id": "docker-dca", "chapter_id": "13-multi-stage-build", "question_id": real.id, "answer": real.answer,
    })
    assert response.status_code == 404
    assert client.get("/api/me/revision", headers=auth).json() == []


def test_quiz_answers_also_feed_the_revision(client: TestClient, auth: dict) -> None:
    start = client.post("/api/courses/docker-dca/chapters/32-compose-syntaxe/quiz/start", headers=auth).json()
    answers = {q["id"]: [0] for q in start["questions"]}
    result = client.post(f"/api/quiz-attempts/{start['attempt_id']}/submit", json={"answers": answers},
                         headers=auth).json()
    wrong = {r["id"] for r in result["results"] if not r["correct"]}
    revision = client.get("/api/me/revision", headers=auth).json()
    assert {r["question"]["id"] for r in revision} == wrong
    assert all(r["chapter_number"] == 32 for r in revision)


def test_late_submission_is_refused_by_the_server(client: TestClient, auth: dict) -> None:
    exam = _start(client, auth)
    with _sessionmaker()() as session:
        attempt = session.get(ExamAttempt, uuid.UUID(exam["attempt_id"]))
        attempt.deadline -= timedelta(hours=1)
        session.commit()
    result = client.post(f"/api/exam-attempts/{exam['attempt_id']}/submit", json={"answers": {}}, headers=auth).json()
    assert result["status"] == "forfeited" and result["forfeit_reason"] == "timeout" and result["results"] == []


def test_forfeit_and_daily_limit(client: TestClient, auth: dict) -> None:
    exam = _start(client, auth)
    forfeit = client.post(f"/api/exam-attempts/{exam['attempt_id']}/forfeit", json={"reason": "blur"}, headers=auth)
    assert forfeit.json()["status"] == "forfeited" and forfeit.json()["score"] == 0
    _start(client, auth)  # 2e examen des dernières 24 h : autorisé
    limited = client.post(f"{EXAM}/start", json={"format": "entrainement"}, headers=auth)
    assert limited.status_code == 429
    info = client.get(EXAM, headers=auth).json()
    assert info["attempts_left"] == 0 and len(info["history"]) == 2


def test_someone_else_exam_is_not_found(client: TestClient, auth: dict) -> None:
    from tests.conftest import login

    exam = _start(client, auth)
    other = login(client)
    response = client.post(f"/api/exam-attempts/{exam['attempt_id']}/submit", json={"answers": {}}, headers=other)
    assert response.status_code == 404
