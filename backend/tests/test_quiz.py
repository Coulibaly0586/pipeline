import uuid

from fastapi.testclient import TestClient

from tests.conftest import login

START = "/api/courses/docker-dca/chapters/13-multi-stage-build/quiz/start"

GOOD_ANSWERS = {
    "image-finale": [1],
    "copy-from": [1],
    "outils-builder": [1],
    "standalone": [1],
    "target": [1],
    "leviers-taille": [2, 0, 1],  # l'ordre ne compte pas
}


def _start(client: TestClient, auth: dict) -> str:
    response = client.post(START, headers=auth)
    assert response.status_code == 200
    return response.json()["attempt_id"]


def _submit(client: TestClient, auth: dict, attempt_id: str, answers: dict) -> tuple[int, dict]:
    response = client.post(
        f"/api/quiz-attempts/{attempt_id}/submit", json={"answers": answers}, headers=auth
    )
    return response.status_code, response.json()


def _forfeit(
    client: TestClient, auth: dict, attempt_id: str, reason: str = "visibility"
) -> tuple[int, dict]:
    response = client.post(
        f"/api/quiz-attempts/{attempt_id}/forfeit", json={"reason": reason}, headers=auth
    )
    return response.status_code, response.json()


def test_start_sends_questions_without_answers(client: TestClient, auth: dict) -> None:
    body = client.post(START, headers=auth).json()
    assert body["max_score"] == 20
    assert len(body["questions"]) == 6
    assert all("answer" not in q and "explanation" not in q for q in body["questions"])


def test_perfect_submission(client: TestClient, auth: dict) -> None:
    code, result = _submit(client, auth, _start(client, auth), GOOD_ANSWERS)
    assert code == 200
    assert result["status"] == "submitted"
    assert result["score"] == result["max_score"] == 20


def test_partial_multiple_choice_gets_zero_on_that_question(client: TestClient, auth: dict) -> None:
    _, result = _submit(client, auth, _start(client, auth), {**GOOD_ANSWERS, "leviers-taille": [0, 1]})
    assert result["score"] == 15
    wrong = next(r for r in result["results"] if r["id"] == "leviers-taille")
    assert wrong["correct"] is False
    assert wrong["expected"] == [0, 1, 2]


def test_cannot_submit_twice(client: TestClient, auth: dict) -> None:
    attempt = _start(client, auth)
    _submit(client, auth, attempt, GOOD_ANSWERS)
    code, _ = _submit(client, auth, attempt, GOOD_ANSWERS)
    assert code == 409


def test_leaving_the_screen_scores_zero_and_reveals_nothing(client: TestClient, auth: dict) -> None:
    attempt = _start(client, auth)
    code, result = _forfeit(client, auth, attempt, "blur")
    assert code == 200
    assert result == {
        "status": "forfeited",
        "forfeit_reason": "blur",
        "score": 0,
        "max_score": 20,
        "results": [],
    }


def test_no_submission_after_forfeit(client: TestClient, auth: dict) -> None:
    attempt = _start(client, auth)
    _forfeit(client, auth, attempt)
    code, _ = _submit(client, auth, attempt, GOOD_ANSWERS)
    assert code == 409


def test_forfeit_is_idempotent_and_keeps_first_reason(client: TestClient, auth: dict) -> None:
    attempt = _start(client, auth)
    _forfeit(client, auth, attempt, "fullscreen")
    code, result = _forfeit(client, auth, attempt, "navigation")
    assert code == 200
    assert result["forfeit_reason"] == "fullscreen"


def test_cannot_forfeit_a_submitted_attempt(client: TestClient, auth: dict) -> None:
    attempt = _start(client, auth)
    _submit(client, auth, attempt, GOOD_ANSWERS)
    code, _ = _forfeit(client, auth, attempt)
    assert code == 409


def test_invalid_reason_and_unknown_attempt(client: TestClient, auth: dict) -> None:
    attempt = _start(client, auth)
    assert _forfeit(client, auth, attempt, "triche")[0] == 422
    assert _forfeit(client, auth, str(uuid.uuid4()))[0] == 404
    assert _submit(client, auth, str(uuid.uuid4()), {})[0] == 404


def test_unknown_question_is_rejected(client: TestClient, auth: dict) -> None:
    code, _ = _submit(client, auth, _start(client, auth), {"intrus": [0]})
    assert code == 422


def test_quiz_requires_login(client: TestClient) -> None:
    assert client.post(START).status_code == 401


def test_daily_attempt_limit(client: TestClient, auth: dict) -> None:
    for _ in range(3):
        _forfeit(client, auth, _start(client, auth))
    response = client.post(START, headers=auth)
    assert response.status_code == 429
    assert "retry_at" in response.json()["detail"]


def test_cannot_touch_another_students_attempt(client: TestClient, auth: dict) -> None:
    attempt = _start(client, auth)
    other = login(client)
    assert _submit(client, other, attempt, GOOD_ANSWERS)[0] == 404
    assert _forfeit(client, other, attempt)[0] == 404
    assert _submit(client, auth, attempt, GOOD_ANSWERS)[0] == 200
