"""Le banc d'essai extrait ses fichiers des étapes du cours : si une étape
change de forme, on le sait dès les tests, sans attendre le banc complet."""

import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "bench"))

from extract import extract  # noqa: E402
from images import collect  # noqa: E402


def test_extract_writes_every_file(tmp_path):
    names = extract(tmp_path)
    assert len(names) == 16
    for name in names:
        content = (tmp_path / name).read_bytes()
        assert content.strip(), name
        assert b"\r" not in content, f"{name} : fins de ligne Windows"


def test_compose_files_are_valid_yaml(tmp_path):
    extract(tmp_path)
    for n in (32, 33, 34, 35):
        compose = yaml.safe_load((tmp_path / f"compose{n}.yml").read_text(encoding="utf-8"))
        assert compose["name"] == "nourri"
    c34 = yaml.safe_load((tmp_path / "compose34.yml").read_text(encoding="utf-8"))
    assert c34["services"]["strapi"]["depends_on"]["postgres"]["condition"] == "service_healthy"
    assert "pg_isready" in c34["services"]["postgres"]["healthcheck"]["test"][1]
    c35 = (tmp_path / "compose35.yml").read_text(encoding="utf-8")
    assert "POSTGRES_PASSWORD: nourri" not in c35 and "${POSTGRES_PASSWORD}" in c35


def test_plans_reference_existing_scenarios_and_chapters():
    for plan_file in sorted((REPO / "bench" / "plans").glob("*.yaml")):
        course = plan_file.stem
        chapters = {p.name for p in (REPO / "courses" / course / "chapters").iterdir()}
        for entry in yaml.safe_load(plan_file.read_text(encoding="utf-8")):
            assert (REPO / "bench" / "scenarios" / course / f"{entry['scenario']}.sh").is_file(), entry
            for ref in entry["checks"]:
                assert ref.split(":")[0] in chapters, (course, ref)


def test_images_are_found_in_courses():
    images = collect()
    assert "postgres:16-alpine" in images
    assert "chrislusf/seaweedfs:4.59" in images
    assert not any(ref.startswith(("nourri-", "localhost")) for ref in images)


def test_memo_is_identical_in_both_projects():
    # Mémo sert au cours Linux et au cours CI/CD : une seule version, deux copies
    linux = (REPO / "projets" / "linux-serveur" / "memo.py").read_bytes()
    cicd = (REPO / "projets" / "cicd-memo" / "memo.py").read_bytes()
    assert linux == cicd, "copie projets/linux-serveur/memo.py vers projets/cicd-memo/memo.py"
