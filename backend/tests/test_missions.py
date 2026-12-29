"""Les mises en situation : un brief, des jalons avec débrief, pas d'examen, et une validation stricte."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.content.loader import ContentError, load_catalog

MISSION = "mission-noteo"


def _mission(racine: Path, brief: str = "", kind: str = "kind: mission\n", prerequis: str = "[]") -> Path:
    cours = racine / "demo"
    jalon = cours / "chapters" / "01-jalon"
    (jalon / "steps").mkdir(parents=True)
    bloc = (
        "mission:\n  entreprise: E\n  demandeur: D\n  demande: d\n  contraintes: [c]\n  livrables: [l]\n"
        f"  prerequis: {prerequis}\n  duree_heures: 2\n"
        if not brief
        else brief
    )
    (cours / "course.yaml").write_text(
        f"{kind}title: Demo\ndescription: d\nlevel: avancé\nicon: sync\nfil_rouge: f\nworkdir: ~/demo\n{bloc}"
        "modules:\n  - title: M\n    description: d\n    chapters: [01-jalon]\n",
        encoding="utf-8",
    )
    (jalon / "chapter.yaml").write_text("title: Jalon\nnumber: 1\nduration_minutes: 10\n", encoding="utf-8")
    (jalon / "theory.md").write_text("Comment on s'y prendrait.", encoding="utf-8")
    (jalon / "corrige.md").write_text("Le débrief.", encoding="utf-8")
    (jalon / "steps" / "01-tache.md").write_text(
        "---\ntitle: Tâche\npoints: 100\nimprevu: true\nchecks:\n  - name: c\n    run: 'true'\n---\nCorps.\n",
        encoding="utf-8",
    )
    return racine


def test_une_mission_valide(tmp_path: Path) -> None:
    course = load_catalog(_mission(tmp_path))["demo"]
    assert course.kind == "mission" and course.mission.duree_heures == 2
    jalon = course.chapters[0]
    assert jalon.corrige == "Le débrief." and jalon.steps[0].imprevu


def test_une_mission_sans_brief_est_refusee(tmp_path: Path) -> None:
    with pytest.raises(ContentError, match="bloc mission"):
        load_catalog(_mission(tmp_path, brief="\n"))


def test_un_cours_avec_un_brief_est_refuse(tmp_path: Path) -> None:
    with pytest.raises(ContentError, match="bloc mission"):
        load_catalog(_mission(tmp_path, kind=""))


def test_un_cours_prerequis_inconnu_est_refuse(tmp_path: Path) -> None:
    with pytest.raises(ContentError, match="prérequis inconnus : nulle-part"):
        load_catalog(_mission(tmp_path, prerequis="[nulle-part]"))


def test_l_api_donne_le_brief_et_les_jalons(client: TestClient) -> None:
    resume = next(c for c in client.get("/api/courses").json() if c["id"] == MISSION)
    assert resume["kind"] == "mission"
    detail = client.get(f"/api/courses/{MISSION}").json()
    assert detail["mission"]["demandeur"].startswith("Camille")
    assert {"docker-dca", "kubernetes-cka", "gitops"} <= set(detail["mission"]["prerequis"])
    jalon = client.get(f"/api/courses/{MISSION}/chapters/05-bascule").json()
    assert jalon["course_kind"] == "mission"
    assert [s["imprevu"] for s in jalon["steps"]] == [False, True]
    # Les cours ordinaires restent des cours
    assert client.get("/api/courses/docker-dca").json()["kind"] == "cours"


def test_pas_d_examen_pour_une_mission(client: TestClient) -> None:
    assert client.get(f"/api/courses/{MISSION}/exam").status_code == 404


def test_les_chiffres_de_l_accueil_ne_comptent_que_les_cours(client: TestClient) -> None:
    stats = client.get("/api/stats").json()
    cours = [c for c in client.get("/api/courses").json() if c["kind"] == "cours"]
    assert stats["courses_total"] == len(cours)


def test_le_debrief_s_ouvre_une_fois_le_jalon_valide(client: TestClient, auth: dict[str, str]) -> None:
    r = client.get(f"/api/me/corriges/{MISSION}/01-etat-des-lieux", headers=auth)
    assert r.status_code == 403 and "débrief" in r.json()["detail"]
