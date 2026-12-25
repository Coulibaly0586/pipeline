"""Backoffice : rôles, utilisateurs, certificats, actualités, journal d'audit et contenu en GitOps."""

import json
import uuid

import httpx
import pytest
from fastapi.testclient import TestClient

from app.config import get_settings
from app.content_editor import GitHubContent, PathError, check_path, get_github_content, validate_changes
from app.db import _sessionmaker
from app.main import app
from app.news import NewsItem
from app.timeutil import utcnow
from tests.conftest import login


@pytest.fixture
def admin(client: TestClient, monkeypatch) -> dict[str, str]:
    monkeypatch.setattr(get_settings(), "admin_logins", "chef-admin")
    return login(client, "chef-admin")


def _user(client: TestClient, admin: dict, login_name: str) -> dict:
    items = client.get("/api/admin/users", params={"q": login_name}, headers=admin).json()["items"]
    return next(u for u in items if u["login"] == login_name)


def test_zones_invisibles_sans_droit(client: TestClient, auth):
    for path in ("/api/admin/overview", "/api/admin/users", "/api/admin/audit", "/api/admin/content/tree"):
        assert client.get(path).status_code == 401
        assert client.get(path, headers=auth).status_code == 404  # on ne révèle pas la zone
    assert client.get("/api/me", headers=auth).json()["role"] == "eleve"


def test_admin_donne_le_role_editeur_et_tout_est_journalise(client: TestClient, admin):
    editeur = login(client, "futur-editeur")
    assert client.get("/api/admin/content/tree", headers=editeur).status_code == 404

    target = _user(client, admin, "futur-editeur")
    updated = client.patch(f"/api/admin/users/{target['id']}", json={"role": "editeur"}, headers=admin)
    assert updated.status_code == 200 and updated.json()["role"] == "editeur"

    # L'éditeur accède au contenu, pas à l'administration
    assert client.get("/api/me", headers=editeur).json()["role"] == "editeur"
    assert client.get("/api/admin/content/tree", headers=editeur).status_code == 200
    assert client.get("/api/admin/users", headers=editeur).status_code == 404

    entries = client.get("/api/admin/audit", params={"action": "user.role"}, headers=admin).json()["items"]
    assert entries[0]["actor_login"] == "chef-admin" and entries[0]["target"] == "futur-editeur"
    assert entries[0]["details"] == {"before": "eleve", "after": "editeur"}


def test_garde_fous_sur_les_admins(client: TestClient, admin):
    me = _user(client, admin, "chef-admin")
    assert me["role_locked"] is True
    assert client.patch(f"/api/admin/users/{me['id']}", json={"suspended": True}, headers=admin).status_code == 400
    assert client.delete(f"/api/admin/users/{me['id']}", headers=admin).status_code == 400


def test_suspendre_deconnecte_et_bloque_la_connexion(client: TestClient, admin):
    eleve = login(client, "eleve-suspendu")
    target = _user(client, admin, "eleve-suspendu")
    assert client.patch(f"/api/admin/users/{target['id']}", json={"suspended": True}, headers=admin).json()["suspended"]
    assert client.get("/api/me", headers=eleve).status_code == 401  # session coupée
    assert client.post("/api/auth/dev", json={"login": "eleve-suspendu"}).status_code == 403

    client.patch(f"/api/admin/users/{target['id']}", json={"suspended": False}, headers=admin)
    assert client.post("/api/auth/dev", json={"login": "eleve-suspendu"}).status_code == 200


def test_remise_a_zero_et_suppression(client: TestClient, admin):
    eleve = login(client, "eleve-a-effacer")
    client.put(
        "/api/me/progress/steps",
        json={"course_id": "docker-dca", "chapter_id": "13-multi-stage-build", "step_id": "01-mode-standalone", "done": True},
        headers=eleve,
    )
    target = _user(client, admin, "eleve-a-effacer")
    assert target["steps"] == 1
    assert client.delete(f"/api/admin/users/{target['id']}/progress", headers=admin).status_code == 204
    assert _user(client, admin, "eleve-a-effacer")["steps"] == 0

    assert client.delete(f"/api/admin/users/{target['id']}", headers=admin).status_code == 204
    assert client.get(f"/api/admin/users/{target['id']}", headers=admin).status_code == 404
    actions = [e["action"] for e in client.get("/api/admin/audit", headers=admin).json()["items"]]
    assert "user.delete" in actions and "user.reset_progress" in actions


def test_vue_d_ensemble(client: TestClient, admin):
    body = client.get("/api/admin/overview", headers=admin).json()
    assert body["users"] >= 1 and body["admins"] >= 1 and body["courses"] >= 6


def test_masquer_un_article(client: TestClient, admin):
    with _sessionmaker()() as session:
        item = NewsItem(source="kubernetes", title="Article à masquer", url=f"https://exemple.org/{uuid.uuid4()}", tags=[], published_at=utcnow())
        session.add(item)
        session.commit()
        item_id = item.id
    assert any(i["id"] == item_id for i in client.get("/api/news").json()["items"])
    client.patch(f"/api/admin/news/items/{item_id}", json={"hidden": True}, headers=admin)
    assert all(i["id"] != item_id for i in client.get("/api/news").json()["items"])
    sources = client.get("/api/admin/news/sources", headers=admin).json()
    assert next(s for s in sources if s["id"] == "kubernetes")["hidden"] >= 1


# ---------------------------------------------------------------- Contenu


def test_chemins_refuses():
    for bad in ("../secret.yaml", "/etc/passwd.yaml", "docker-dca/script.sh", "a/../../b.md", ".git/config.yaml"):
        with pytest.raises(PathError):
            check_path(bad)
    assert check_path("docker-dca/course.yaml").as_posix() == "docker-dca/course.yaml"


def test_validation_avec_le_vrai_chargeur():
    ok = validate_changes({"glossaire.yaml": open(get_settings().courses_dir / "glossaire.yaml", encoding="utf-8").read()})
    assert ok["ok"] and "tout est valide" in ok["summary"]

    assert not validate_changes({"README.md": "# racine"})["ok"]  # seul le glossaire est à la racine

    broken = validate_changes({"docker-dca/chapters/13-multi-stage-build/chapter.yaml": "title: Sans numéro\n"})
    assert not broken["ok"] and "13-multi-stage-build/chapter.yaml" in broken["errors"][0]
    assert "\\" not in broken["errors"][0] and str(get_settings().courses_dir) not in broken["errors"][0]


def test_lire_un_fichier_et_creer_un_chapitre(client: TestClient, admin):
    body = client.get("/api/admin/content/file", params={"path": "linux-essentiels/course.yaml"}, headers=admin).json()
    assert "modules:" in body["content"]
    assert client.get("/api/admin/content/file", params={"path": "../.env"}, headers=admin).status_code == 400

    files = client.post(
        "/api/admin/content/scaffold/chapter",
        json={"course_id": "linux-essentiels", "module_index": 3, "chapter_id": "11-cron-et-timers", "title": "Cron et timers"},
        headers=admin,
    ).json()
    assert "- 11-cron-et-timers" in files["linux-essentiels/course.yaml"]
    assert "linux-essentiels/chapters/11-cron-et-timers/steps/01-premiere-etape.md" in files
    result = client.post("/api/admin/content/validate", json={"changes": files}, headers=admin).json()
    assert result["ok"], result["errors"]


def _fake_github(calls: list) -> GitHubContent:
    def handler(request: httpx.Request) -> httpx.Response:
        calls.append((request.method, request.url.path, json.loads(request.content) if request.content else None))
        path = request.url.path
        if path.endswith("/git/ref/heads/main"):
            return httpx.Response(200, json={"object": {"sha": "base123"}})
        if "/git/commits/" in path:
            return httpx.Response(200, json={"tree": {"sha": "tree123"}})
        if path.endswith("/git/trees"):
            return httpx.Response(201, json={"sha": "newtree"})
        if path.endswith("/git/commits"):
            return httpx.Response(201, json={"sha": "commit456"})
        if path.endswith("/git/refs"):
            return httpx.Response(201, json={"ref": "ok"})
        if path.endswith("/pulls"):
            return httpx.Response(201, json={"number": 42, "html_url": "https://github.com/o/r/pull/42"})
        if path.endswith("/pulls/42"):
            return httpx.Response(200, json={"state": "closed", "merged": True})
        return httpx.Response(404)

    return GitHubContent("jeton-de-test", "o/r", "main", "courses", transport=httpx.MockTransport(handler))


def test_proposition_devient_une_pull_request(client: TestClient, admin):
    calls: list = []
    app.dependency_overrides[get_github_content] = lambda: _fake_github(calls)
    try:
        path = "linux-essentiels/chapters/01-shell-arborescence/theory.md"
        original = client.get("/api/admin/content/file", params={"path": path}, headers=admin).json()["content"]
        created = client.post(
            "/api/admin/content/proposals",
            json={"title": "Précise la théorie du chapitre 1", "description": "Une phrase de plus.", "changes": {path: original + "\nUne phrase de plus.\n"}},
            headers=admin,
        )
        assert created.status_code == 201, created.text
        assert created.json()["pr_number"] == 42 and created.json()["state"] == "open"

        tree = next(body for method, url, body in calls if url.endswith("/git/trees"))
        assert tree["base_tree"] == "tree123"
        assert tree["tree"][0]["path"] == f"courses/{path}" and tree["tree"][0]["content"].endswith("Une phrase de plus.\n")
        ref = next(body for method, url, body in calls if url.endswith("/git/refs"))
        assert ref["ref"].startswith("refs/heads/backoffice/precise-la-theorie-du-chapitre-1-")

        listed = client.get("/api/admin/content/proposals", headers=admin).json()
        assert listed[0]["state"] == "merged"

        # Un contenu invalide n'atteint jamais GitHub
        calls.clear()
        bad = client.post(
            "/api/admin/content/proposals",
            json={"title": "Casse le chapitre", "changes": {"linux-essentiels/chapters/01-shell-arborescence/chapter.yaml": "nimporte: quoi\n"}},
            headers=admin,
        )
        assert bad.status_code == 422 and calls == []
    finally:
        app.dependency_overrides.pop(get_github_content, None)


def test_proposition_sans_jeton(client: TestClient, admin):
    response = client.post(
        "/api/admin/content/proposals",
        json={"title": "Sans jeton GitHub", "changes": {"glossaire.yaml": "entries: []\n"}},
        headers=admin,
    )
    assert response.status_code == 503
