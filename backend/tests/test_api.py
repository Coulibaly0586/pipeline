from fastapi.testclient import TestClient

from app.content.loader import get_catalog

CHAPTER = "/api/courses/docker-dca/chapters/13-multi-stage-build"


def test_health(client: TestClient) -> None:
    assert client.get("/health").json() == {"status": "ok"}
    assert client.get("/health/ready").json()["database"] == "ok"


def test_list_courses_available_first(client: TestClient) -> None:
    courses = client.get("/api/courses").json()
    statuses = [c["status"] for c in courses]
    # Tous les cours disponibles d'abord, puis ceux à venir
    assert statuses == sorted(statuses, key=lambda s: s != "available")
    assert {"docker-dca", "linux-essentiels"} <= {c["id"] for c in courses if c["status"] == "available"}


def test_course_detail_has_modules_in_program_order(client: TestClient) -> None:
    course = client.get("/api/courses/docker-dca").json()
    assert course["module_count"] == 8  # 7 modules + le projet final
    assert course["chapter_count"] == 38
    images = course["modules"][2]
    assert images["title"] == "Images et Dockerfile"
    titles = [e.get("id") or e["title"] for e in images["entries"]]
    assert titles[3] == "13-multi-stage-build"  # entre les chapitres à venir
    assert images["entries"][3]["max_score"] == 100


def test_unknown_course_and_chapter_return_404(client: TestClient) -> None:
    assert client.get("/api/courses/nope").status_code == 404
    assert client.get("/api/courses/docker-dca/chapters/nope").status_code == 404


def test_chapter_hides_quiz_questions_and_check_commands(client: TestClient) -> None:
    response = client.get(CHAPTER)
    assert response.status_code == 200
    chapter = response.json()
    assert chapter["module"] == {"number": 2, "title": "Images et Dockerfile"}
    # Les questions n'arrivent qu'au démarrage du quiz
    assert chapter["quiz"] == {"question_count": 6, "points": 20}
    assert "image-finale" not in response.text
    source = get_catalog()["docker-dca"].chapter("13-multi-stage-build")
    for public, step in zip(chapter["steps"], source.steps, strict=True):
        # seuls les intitulés des vérifications sont exposés, pas les commandes
        assert public["checks"] == [check.name for check in step.checks]
    assert chapter["practice_points"] == 80


def test_chapter_navigation_follows_program_order(client: TestClient) -> None:
    first = client.get("/api/courses/docker-dca/chapters/00-anatomie-de-docker").json()
    assert first["previous"] is None
    assert first["next"]["id"] == "01-projet-nourri"
    # On passe d'un module à l'autre sans trou : 09 (module 1) -> 10 (module 2)
    module_change = client.get("/api/courses/docker-dca/chapters/10-dockerfile-instructions").json()
    assert module_change["previous"]["id"] == "09-inspecter-monitorer-daemon"
    middle = client.get(CHAPTER).json()
    assert middle["previous"]["id"] == "12-cache-de-build"
    assert middle["next"] == {"id": "14-dockerfile-strapi", "number": 14, "title": middle["next"]["title"]}
    end_of_module = client.get("/api/courses/docker-dca/chapters/15-arg-env-inspection").json()
    assert end_of_module["next"]["id"] == "16-registre-prive"  # module 2 -> module 3
    last = client.get("/api/courses/docker-dca/chapters/37-projet-final").json()
    assert last["next"] is None


def test_chapter_summary_has_step_count(client: TestClient) -> None:
    course = client.get("/api/courses/docker-dca").json()
    entries = [e for m in course["modules"] for e in m["entries"] if "id" in e]
    assert {e["id"]: e["step_count"] for e in entries}["13-multi-stage-build"] == 5


def test_projet_final_is_flagged_in_summary_and_chapter(client: TestClient) -> None:
    course = client.get("/api/courses/kubernetes-cka").json()
    entries = {e["id"]: e for m in course["modules"] for e in m["entries"] if "id" in e}
    assert entries["12-projet-final"]["projet"] is True
    assert entries["01-architecture-cluster"]["projet"] is False
    chapter = client.get("/api/courses/kubernetes-cka/chapters/12-projet-final").json()
    assert chapter["projet"] is True
    assert chapter["quiz"] is None  # un projet est noté par ses vérifications, sans quiz
