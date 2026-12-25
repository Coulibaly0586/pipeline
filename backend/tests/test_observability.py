import json
import logging

import pytest
from fastapi.testclient import TestClient
from prometheus_client import REGISTRY

from app.config import get_settings
from app.observability import JsonFormatter, request_id
from tests.conftest import login


def sample(name: str, **labels: str) -> float:
    return REGISTRY.get_sample_value(name, labels) or 0.0


def test_metrics_use_route_templates_not_real_urls(client: TestClient) -> None:
    client.get("/api/courses/docker-dca")
    body = client.get("/metrics").text
    assert 'route="/api/courses/{course_id}"' in body
    assert 'route="/api/courses/docker-dca"' not in body  # une série par URL réelle exploserait Prometheus
    assert "pipeline_http_request_duration_seconds_bucket" in body
    assert 'route="/metrics"' not in body  # le scraping ne se compte pas lui-même


def test_request_id_is_echoed_or_created(client: TestClient) -> None:
    assert client.get("/health", headers={"X-Request-ID": "abc123"}).headers["X-Request-ID"] == "abc123"
    assert len(client.get("/health").headers["X-Request-ID"]) == 16


def test_business_metrics_count_step_checks(client: TestClient, auth: dict) -> None:
    labels = {"course": "docker-dca", "chapter": "13-multi-stage-build"}
    before_ok = sample("pipeline_step_checks_total", **labels, result="validee")
    before_ko = sample("pipeline_step_checks_total", **labels, result="refusee")
    for exit_code in (0, 1):
        client.post("/api/cli/verify", headers=auth, json={
            "course_id": "docker-dca", "chapter_id": "13-multi-stage-build", "step_id": "01-mode-standalone",
            "results": [{"index": 0, "exit_code": exit_code, "stdout": ""}],
        })
    assert sample("pipeline_step_checks_total", **labels, result="validee") == before_ok + 1
    assert sample("pipeline_step_checks_total", **labels, result="refusee") == before_ko + 1


def test_json_log_line_carries_the_request_id() -> None:
    token = request_id.set("rid-42")
    try:
        record = logging.LogRecord("pipeline", logging.INFO, __file__, 1, "requête", None, None)
        record.fields = {"route": "/health", "status": 200}
        line = json.loads(JsonFormatter().format(record))
    finally:
        request_id.reset(token)
    assert line["request_id"] == "rid-42" and line["route"] == "/health" and line["level"] == "info"
    assert line["ts"].endswith("Z")


@pytest.fixture
def admin_login(monkeypatch: pytest.MonkeyPatch) -> str:
    monkeypatch.setattr(get_settings(), "admin_logins", "Prof-Admin, autre")
    return "prof-admin"


def test_feedback_summary_is_hidden_from_students(client: TestClient, auth: dict, admin_login: str) -> None:
    assert client.get("/api/admin/feedback").status_code == 401
    assert client.get("/api/admin/feedback", headers=auth).status_code == 404  # on ne révèle pas la zone
    assert client.get("/api/me", headers=auth).json()["is_admin"] is False


def test_admin_reads_feedback_least_helpful_first(client: TestClient, admin_login: str) -> None:
    for chapter, helpful, comment in [
        ("32-compose-syntaxe", True, None),
        ("33-compose-stack-nourri", False, "Le YAML est trop long à recopier"),
        ("33-compose-stack-nourri", False, None),
    ]:
        client.post("/api/feedback", json={
            "course_id": "docker-dca", "chapter_id": chapter, "helpful": helpful, "comment": comment,
        })
    admin = login(client, admin_login)
    assert client.get("/api/me", headers=admin).json()["is_admin"] is True
    summary = client.get("/api/admin/feedback", headers=admin).json()
    first = summary[0]
    assert first["chapter_id"] == "33-compose-stack-nourri" and first["not_helpful"] >= 2
    assert first["chapter_number"] == 33
    assert "Le YAML est trop long à recopier" in [c["comment"] for c in first["comments"]]
