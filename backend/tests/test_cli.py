import pytest
from fastapi.testclient import TestClient

from app.checks import evaluate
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
