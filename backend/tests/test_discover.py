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
    from app.content.loader import get_catalog

    stats = client.get("/api/stats").json()
    available = [c for c in get_catalog().values() if c.status == "available" and c.kind == "cours"]  # sans les mises en situation
    chapters = [ch for c in available for ch in c.chapters]
    # Les chiffres affichés sur l'accueil sont la somme du contenu réel, rien en dur
    assert stats["courses_available"] == len(available) >= 2
    assert stats["chapters_available"] == len(chapters)
    assert stats["steps"] == sum(len(ch.steps) for ch in chapters)
    assert stats["quiz_questions"] == sum(len(ch.quiz) for ch in chapters)
    assert stats["checks"] == sum(len(s.checks) for ch in chapters for s in ch.steps)
    assert stats["chapters_total"] >= stats["chapters_available"]
    assert stats["hours"] == round(sum(ch.duration_minutes for ch in chapters) / 60, 1)


def test_glossary_is_sorted_and_links_to_chapters(client: TestClient) -> None:
    terms = client.get("/api/glossary").json()
    assert len(terms) >= 10
    names = [t["term"].lower() for t in terms]
    assert names == sorted(names, key=lambda n: n.replace("é", "e"))
    layer = next(t for t in terms if t["id"] == "layer")
    assert layer["see"] == "docker-dca/11-layers-copy-on-write"
    assert all(len(t["definition"]) <= 280 for t in terms)


def test_feedback_anonymous_and_logged_in(client: TestClient, auth: dict) -> None:
    body = {"course_id": "docker-dca", "chapter_id": "13-multi-stage-build", "helpful": True}
    assert client.post("/api/feedback", json=body).status_code == 201
    response = client.post("/api/feedback", json={**body, "helpful": False, "comment": "  trop court "}, headers=auth)
    assert response.status_code == 201


def test_feedback_validation(client: TestClient) -> None:
    body = {"course_id": "docker-dca", "chapter_id": "inconnu", "helpful": True}
    assert client.post("/api/feedback", json=body).status_code == 404
    body = {"course_id": "docker-dca", "chapter_id": "13-multi-stage-build", "helpful": True, "comment": "x" * 501}
    assert client.post("/api/feedback", json=body).status_code == 422
