import pytest
from fastapi.testclient import TestClient

from app.checks import evaluate
from app.content.loader import get_catalog
from app.content.models import Expect

CH13 = "/api/cli/chapters/docker-dca/13"


@pytest.mark.parametrize(
    ("expect", "exit_code", "stdout", "passed"),
    [
        ({"exit_code": 0}, 0, "", True),
        ({"exit_code": 0}, 1, "", False),
        ({"equals": "1001"}, 0, "1001\n", True),
        ({"equals": "1001"}, 0, "0", False),
        ({"contains": "server.js"}, 0, "a\nserver.js\n", True),
        ({"exit_code": 0, "not_contains": "npm ci"}, 0, "RUN npm ci", False),
        ({"exit_code": 0, "not_contains": "npm ci"}, 1, "", False),  # commande en échec
        ({"matches": "^v22\\."}, 0, "v22.11.0", True),
        ({"lt": 300}, 0, "299", True),
        ({"lt": 300}, 0, "pas un nombre", False),
        ({"gt": 2}, 0, "3", True),
        ({"exit_code": 0, "contains": "ok"}, 0, "ko", False),  # ET logique
    ],
)
def test_evaluate(expect: dict, exit_code: int, stdout: str, passed: bool) -> None:
    assert evaluate(Expect(**expect), exit_code, stdout) is passed


def test_cli_endpoints_require_login(client: TestClient) -> None:
    assert client.get(CH13).status_code == 401
    assert client.get("/api/cli/whoami").status_code == 401


def test_download_is_public(client: TestClient) -> None:
    response = client.get("/api/cli/download")
    assert response.status_code == 200
    assert response.text.startswith("#!/usr/bin/env python3")


def test_chapter_by_number_sends_commands_but_not_expectations(client: TestClient, auth: dict) -> None:
    response = client.get(CH13, headers=auth)
    assert response.status_code == 200
    chapter = response.json()
    assert chapter["chapter_id"] == "13-multi-stage-build"
    assert chapter["workdir"] == "~/nourri"
    assert [s["index"] for s in chapter["steps"]] == [1, 2, 3, 4, 5]
    assert "run" in chapter["steps"][0]["checks"][0]
    assert "expect" not in response.text and "300000000" not in response.text
    assert client.get("/api/cli/chapters/docker-dca/99", headers=auth).status_code == 404


def _verify(client: TestClient, auth: dict, results: list[dict]):
    return client.post(
        "/api/cli/verify",
        json={
            "course_id": "docker-dca",
            "chapter_id": "13-multi-stage-build",
            "step_id": "01-mode-standalone",
            "results": results,
        },
        headers=auth,
    )


def test_failed_verification_gives_hints_and_saves_nothing(client: TestClient, auth: dict) -> None:
    result = _verify(client, auth, [{"index": 0, "exit_code": 1, "stdout": ""}]).json()
    assert result["passed"] is False
    assert result["points"] == 0
    assert result["hints"]
    assert client.get("/api/me/progress", headers=auth).json() == []


def test_missing_result_counts_as_failed(client: TestClient, auth: dict) -> None:
    assert _verify(client, auth, []).json()["passed"] is False


def test_successful_verification_marks_step_verified(client: TestClient, auth: dict) -> None:
    result = _verify(client, auth, [{"index": 0, "exit_code": 0, "stdout": ""}]).json()
    assert result == {
        "passed": True,
        "points": 10,
        "checks": [{"name": result["checks"][0]["name"], "passed": True}],
        "hints": [],
    }
    progress = client.get("/api/me/progress", headers=auth).json()[0]
    assert progress["steps"] == progress["verified"] == ["01-mode-standalone"]


def test_cli_token_works_for_the_cli(client: TestClient, auth: dict) -> None:
    token = client.post("/api/cli/token", headers=auth).json()["token"]
    me = client.get("/api/cli/whoami", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200


def test_chapter_zero_and_padded_numbers(client: TestClient, auth: dict) -> None:
    for number in ("0", "00"):
        response = client.get(f"/api/cli/chapters/docker-dca/{number}", headers=auth)
        assert response.status_code == 200
        assert response.json()["chapter_id"] == "00-anatomie-de-docker"
    assert client.get("/api/cli/chapters/docker-dca/013", headers=auth).json()["number"] == 13


def test_status_requires_login_and_known_course(client: TestClient, auth: dict) -> None:
    assert client.get("/api/cli/status/docker-dca").status_code == 401
    assert client.get("/api/cli/status/inconnu", headers=auth).status_code == 404


def test_status_of_a_new_student_points_to_the_first_practical_step(client: TestClient, auth: dict) -> None:
    status = client.get("/api/cli/status/docker-dca", headers=auth).json()
    assert len(status["chapters"]) == 37
    assert not any(s["verified"] for c in status["chapters"] for s in c["steps"])
    # Le chapitre 00 n'a que de la théorie : la première étape est au chapitre 01
    assert status["chapters"][0]["steps"] == []
    assert status["next"]["chapter_number"] == 1 and status["next"]["step_index"] == 1
    assert "expect" not in str(status)


def test_status_counts_only_verified_steps(client: TestClient, auth: dict) -> None:
    # Cocher « étape faite » sur le site ne compte pas comme une vérification
    client.put(
        "/api/me/progress/steps",
        json={"course_id": "docker-dca", "chapter_id": "13-multi-stage-build", "step_id": "01-mode-standalone", "done": True},
        headers=auth,
    )
    ch13 = lambda s: next(c for c in s["chapters"] if c["number"] == 13)  # noqa: E731
    assert not ch13(client.get("/api/cli/status/docker-dca", headers=auth).json())["steps"][0]["verified"]

    assert _verify(client, auth, [{"index": 0, "exit_code": 0, "stdout": ""}]).json()["passed"]
    step = ch13(client.get("/api/cli/status/docker-dca", headers=auth).json())["steps"][0]
    assert step["verified"] and step["id"] == "01-mode-standalone"


def test_chapter_sends_hints_for_pipeline_hint(client: TestClient, auth: dict) -> None:
    steps = client.get(CH13, headers=auth).json()["steps"]
    assert any(step["hints"] for step in steps)


def test_toutes_les_routes_de_la_cli_sont_relayees_par_le_site() -> None:
    """Le site ne relaie que /api/cli/* vers l'API : une autre route échouerait en silence."""
    import re
    from pathlib import Path

    source = (Path(__file__).resolve().parents[2] / "cli" / "pipeline.py").read_text(encoding="utf-8")
    paths = re.findall(r"[\"'](/api/[^\"'{]*)", source)
    assert paths and all(p.startswith("/api/cli/") for p in paths), paths


def test_indice_revele_dans_le_terminal(client: TestClient, auth: dict) -> None:
    from sqlalchemy import select

    from app.analytics import HintReveal
    from app.db import _sessionmaker

    course = get_catalog()["kubernetes-cka"]
    chapter = course.chapters[1]
    step = next(s for s in chapter.steps if len(s.hints) >= 2)
    body = {"course_id": course.id, "chapter_id": chapter.id, "step_id": step.id, "level": 2}
    assert client.post("/api/cli/hints", json=body).status_code == 401
    assert client.post("/api/cli/hints", json=body, headers=auth).status_code == 204
    assert client.post("/api/cli/hints", json=body | {"level": len(step.hints) + 1}, headers=auth).status_code == 404
    user_id = client.get("/api/me", headers=auth).json()["user"]["id"]
    with _sessionmaker()() as session:
        rows = session.execute(
            select(HintReveal.level, HintReveal.source).where(HintReveal.user_id == user_id).order_by(HintReveal.level)
        ).all()
    assert [tuple(r) for r in rows] == [(1, "cli"), (2, "cli")]
