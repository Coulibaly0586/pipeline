import httpx
import pytest
from fastapi.testclient import TestClient

from app.auth import GitHubClient, GitHubError, GitHubProfile, get_github
from app.main import app
from tests.conftest import login

STEPS = "/api/me/progress/steps"
CH13 = {"course_id": "docker-dca", "chapter_id": "13-multi-stage-build"}


class FakeGitHub(GitHubClient):
    """GitHub simulé : aucun appel réseau pendant les tests."""

    def __init__(self) -> None:
        super().__init__("id", "secret")

    def exchange_code(self, code: str, redirect_uri: str) -> str:
        if code != "bon-code":
            raise GitHubError("code OAuth refusé par GitHub")
        return "gho_token"

    def get_profile(self, access_token: str) -> GitHubProfile:
        return GitHubProfile(424242, "octo-eleve", "Octo Élève", "https://avatars.example/1")


def test_me_requires_login(client: TestClient) -> None:
    assert client.get("/api/me").status_code == 401
    assert client.get("/api/me", headers={"Authorization": "Bearer faux"}).status_code == 401


def test_dev_login_is_stable_and_me_works(client: TestClient) -> None:
    first = client.get("/api/me", headers=login(client, "alice")).json()
    second = client.get("/api/me", headers=login(client, "alice")).json()
    assert first["user"]["id"] == second["user"]["id"]
    assert first["user"]["login"] == "alice"
    assert first["quiz_attempts_per_day"] == 3


def test_logout_invalidates_the_token(client: TestClient, auth: dict) -> None:
    assert client.post("/api/auth/logout", headers=auth).status_code == 204
    assert client.get("/api/me", headers=auth).status_code == 401


def test_github_not_configured(client: TestClient) -> None:
    response = client.get("/api/auth/github/url", params={"state": "s", "redirect_uri": "http://x"})
    assert response.status_code == 503


def test_github_login_flow(client: TestClient) -> None:
    app.dependency_overrides[get_github] = FakeGitHub
    try:
        url = client.get(
            "/api/auth/github/url", params={"state": "abc", "redirect_uri": "http://localhost:3000/cb"}
        ).json()["url"]
        assert url.startswith("https://github.com/login/oauth/authorize?")
        assert "state=abc" in url

        bad = client.post("/api/auth/github", json={"code": "faux", "redirect_uri": "http://x"})
        assert bad.status_code == 400

        result = client.post("/api/auth/github", json={"code": "bon-code", "redirect_uri": "http://x"})
        assert result.status_code == 200
        token = result.json()["token"]
        me = client.get("/api/me", headers={"Authorization": f"Bearer {token}"}).json()
        assert me["user"]["login"] == "octo-eleve"
    finally:
        app.dependency_overrides.clear()


def test_step_progress_round_trip(client: TestClient, auth: dict) -> None:
    assert client.get("/api/me/progress", headers=auth).json() == []
    put = lambda step, done: client.put(  # noqa: E731
        STEPS, json={**CH13, "step_id": step, "done": done}, headers=auth
    )
    assert put("01-mode-standalone", True).status_code == 204
    assert put("01-mode-standalone", True).status_code == 204  # idempotent
    assert put("02-dockerfile-multi-stage", True).status_code == 204
    assert put("02-dockerfile-multi-stage", False).status_code == 204
    progress = client.get("/api/me/progress", headers=auth).json()
    assert progress == [
        {**CH13, "steps": ["01-mode-standalone"], "verified": [], "best_quiz": None, "attempts_24h": 0}
    ]


def test_unknown_step_is_rejected(client: TestClient, auth: dict) -> None:
    response = client.put(STEPS, json={**CH13, "step_id": "99-intrus", "done": True}, headers=auth)
    assert response.status_code == 404


def test_progress_includes_best_quiz_and_attempts(client: TestClient, auth: dict) -> None:
    start = "/api/courses/docker-dca/chapters/13-multi-stage-build/quiz/start"
    for answers in ({"image-finale": [1]}, {"image-finale": [1], "copy-from": [1]}):
        attempt = client.post(start, headers=auth).json()["attempt_id"]
        client.post(f"/api/quiz-attempts/{attempt}/submit", json={"answers": answers}, headers=auth)
    progress = client.get("/api/me/progress", headers=auth).json()
    assert progress[0]["best_quiz"] == 6
    assert progress[0]["attempts_24h"] == 2


def test_import_merges_only_valid_steps(client: TestClient, auth: dict) -> None:
    items = [
        {**CH13, "steps": ["01-mode-standalone", "99-intrus"]},
        {"course_id": "nope", "chapter_id": "x", "steps": ["a"]},
    ]
    assert client.post("/api/me/progress/import", json={"items": items}, headers=auth).status_code == 204
    progress = client.get("/api/me/progress", headers=auth).json()
    assert progress[0]["steps"] == ["01-mode-standalone"]


def test_auth_config(client: TestClient) -> None:
    assert client.get("/api/auth/config").json() == {"github": False, "dev": True}


def test_admin_par_identifiant_github_meme_apres_un_renommage(client: TestClient, monkeypatch) -> None:
    from app.config import get_settings

    monkeypatch.setattr(get_settings(), "admin_github_ids", "424242")
    app.dependency_overrides[get_github] = FakeGitHub
    try:
        token = client.post("/api/auth/github", json={"code": "bon-code", "redirect_uri": "http://x"}).json()["token"]
        assert client.get("/api/me", headers={"Authorization": f"Bearer {token}"}).json()["role"] == "admin"
    finally:
        app.dependency_overrides.clear()
    # Un compte de développement ne peut pas se faire passer pour cet identifiant
    assert client.get("/api/me", headers=login(client, "424242")).json()["role"] == "eleve"


def test_admin_par_pseudo_previent_dans_les_logs(client: TestClient, monkeypatch, caplog) -> None:
    from app.config import get_settings

    monkeypatch.setattr(get_settings(), "admin_logins", "octo-eleve")
    app.dependency_overrides[get_github] = FakeGitHub
    try:
        with caplog.at_level("WARNING", logger="pipeline"):
            client.post("/api/auth/github", json={"code": "bon-code", "redirect_uri": "http://x"})
    finally:
        app.dependency_overrides.clear()
    record = next(r for r in caplog.records if "ADMIN_GITHUB_IDS" in r.getMessage())
    assert record.fields["admin_github_ids"] == "424242"


def test_compte_de_dev_sans_droits_quand_la_connexion_dev_est_coupee(client: TestClient, monkeypatch) -> None:
    from app.config import get_settings

    monkeypatch.setattr(get_settings(), "admin_logins", "ancien-admin")
    headers = login(client, "ancien-admin")  # session ouverte pendant que la connexion dev était active
    assert client.get("/api/me", headers=headers).json()["role"] == "admin"
    monkeypatch.setattr(get_settings(), "auth_dev_login", False)
    assert client.get("/api/me", headers=headers).json()["role"] == "eleve"
    assert client.get("/api/admin/users", headers=headers).status_code == 404


def test_identifiants_admin_invalides_refuses_au_demarrage() -> None:
    import pytest
    from pydantic import ValidationError

    from app.config import Settings

    with pytest.raises(ValidationError, match="ADMIN_GITHUB_IDS"):
        Settings(admin_github_ids="12, octocat")
    assert Settings(admin_github_ids=" 12 ,34,").admin_by_id(34)


# --- Le motif exact des refus de GitHub, pour savoir quoi corriger ---



def _github_qui_repond(corps: dict | None = None, panne: bool = False) -> GitHubClient:
    def handler(request: httpx.Request) -> httpx.Response:
        if panne:
            raise httpx.ConnectError("réseau coupé", request=request)
        assert request.url.path == "/login/oauth/access_token"
        assert b"client_secret=le-secret" in request.content  # le secret part bien vers GitHub…
        return httpx.Response(200, json=corps or {})

    return GitHubClient("Ov23li-test", "le-secret", transport=httpx.MockTransport(handler))


@pytest.mark.parametrize(
    ("corps", "attendu"),
    [
        ({"error": "incorrect_client_credentials"}, "GITHUB_CLIENT_SECRET"),
        ({"error": "redirect_uri_mismatch"}, "Authorization callback URL"),
        ({"error": "bad_verification_code"}, "réessayer"),
        ({"error": "autre_chose", "error_description": "Explication de GitHub"}, "Explication de GitHub"),
    ],
)
def test_le_refus_de_github_donne_son_motif_et_quoi_verifier(corps: dict, attendu: str) -> None:
    with pytest.raises(GitHubError) as exc:
        _github_qui_repond(corps).exchange_code("code", "https://x/auth/github/callback")
    assert corps["error"] in str(exc.value) and attendu in str(exc.value)
    assert "le-secret" not in str(exc.value)  # …mais n'apparaît jamais dans le motif


def test_github_injoignable_est_un_refus_explicite() -> None:
    with pytest.raises(GitHubError, match="GitHub injoignable depuis l'API : ConnectError"):
        _github_qui_repond(panne=True).exchange_code("code", "https://x")


def test_un_echange_reussi_rend_le_jeton() -> None:
    assert _github_qui_repond({"access_token": "gho_ok"}).exchange_code("code", "https://x") == "gho_ok"


def test_le_motif_du_refus_est_dans_les_journaux(client: TestClient, caplog) -> None:
    app.dependency_overrides[get_github] = lambda: _github_qui_repond({"error": "incorrect_client_credentials"})
    try:
        with caplog.at_level("WARNING", logger="pipeline"):
            r = client.post("/api/auth/github", json={"code": "c", "redirect_uri": "https://x"})
    finally:
        app.dependency_overrides.clear()
    assert r.status_code == 400
    record = next(r for r in caplog.records if r.getMessage() == "connexion GitHub refusée")
    assert "incorrect_client_credentials" in record.fields["motif"]
    assert "le-secret" not in record.fields["motif"]
