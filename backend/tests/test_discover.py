from fastapi.testclient import TestClient

from app.search import normalize, plain


def test_normalize_keeps_length_and_removes_accents() -> None:
    assert normalize("Déboguer ÉTAPE") == "deboguer etape"
    assert len(normalize("à é î ô ü ç")) == len("à é î ô ü ç")


def test_plain_strips_markdown() -> None:
    assert plain("## Titre\n**gras** `code` [lien](http://x)") == "Titre gras code lien"


def test_search_finds_commands_in_steps(client: TestClient) -> None:
    hits = client.get("/api/search", params={"q": "docker history"}).json()
    assert hits, "la commande docker history apparaît dans plusieurs étapes"
    assert all(h["anchor"].startswith(("step-", "essentiel")) or h["kind"] == "chapitre" for h in hits)


def test_search_ignores_accents_and_case(client: TestClient) -> None:
    with_accent = client.get("/api/search", params={"q": "Déboguer"}).json()
    without = client.get("/api/search", params={"q": "deboguer"}).json()
    assert with_accent == without
    assert any(h["chapter_id"] == "13-multi-stage-build" for h in with_accent)


def test_title_matches_rank_first(client: TestClient) -> None:
    first = client.get("/api/search", params={"q": "multi-stage"}).json()[0]
    assert first["chapter_id"] == "13-multi-stage-build"
    assert first["kind"] == "chapitre"


def test_all_terms_required_and_empty_query(client: TestClient) -> None:
    assert client.get("/api/search", params={"q": "docker zzzintrouvable"}).json() == []
    assert client.get("/api/search", params={"q": "a"}).json() == []  # mots trop courts
    assert client.get("/api/search", params={"q": ""}).status_code == 422


def test_stats_are_computed_from_content(client: TestClient) -> None:
    stats = client.get("/api/stats").json()
    assert stats["courses_available"] == 1
    assert stats["chapters_available"] == 6
    assert stats["chapters_total"] == 60
    assert stats["steps"] == 25
    assert stats["quiz_questions"] == 36
    assert stats["checks"] > 50
    assert stats["hours"] == 4.3
