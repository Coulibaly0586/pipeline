from pathlib import Path

import pytest

from app.config import get_settings
from app.content.loader import ContentError, load_catalog, load_course


def test_real_catalog_is_valid() -> None:
    catalog = load_catalog(get_settings().courses_dir)
    assert "docker-dca" in catalog
    chapter = catalog["docker-dca"].chapter("13-multi-stage-build")
    assert chapter is not None
    assert chapter.practice_points + chapter.quiz_points == 100


def _course_yaml(chapters: str, status: str = "available") -> str:
    return (
        f"title: Demo\ndescription: d\nlevel: débutant\nstatus: {status}\nicon: terminal\n"
        f"fil_rouge: f\nworkdir: ~/demo\n"
        f"modules:\n  - title: M\n    description: d\n    chapters: {chapters}\n"
    )


def _write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


@pytest.fixture
def course_dir(tmp_path: Path) -> Path:
    root = tmp_path / "demo"
    _write(root / "course.yaml", _course_yaml("[01-intro, {soon: Plus tard}]"))
    chapter = root / "chapters" / "01-intro"
    _write(chapter / "chapter.yaml", "title: Intro\nnumber: 1\nduration_minutes: 10\n")
    _write(chapter / "theory.md", "Théorie")
    _write(
        chapter / "steps" / "01-a.md",
        "---\ntitle: A\npoints: 5\nchecks:\n  - name: ok\n    run: 'true'\n---\nFais A.\n",
    )
    return root


def test_minimal_course_loads(course_dir: Path) -> None:
    course = load_course(course_dir)
    assert course.total_entries == 2
    assert course.module_of("01-intro") is course.modules[0]
    step = course.chapters[0].steps[0]
    assert step.id == "01-a"
    assert step.checks[0].expect.exit_code == 0  # valeur par défaut
    assert course.chapters[0].quiz == []


def test_unknown_key_is_rejected(course_dir: Path) -> None:
    step = course_dir / "chapters" / "01-intro" / "steps" / "01-a.md"
    step.write_text(
        "---\ntitle: A\npoints: 5\nchecks:\n  - name: ok\n    run: 'true'\n    expcet: {}\n---\nA\n",
        encoding="utf-8",
    )
    with pytest.raises(ContentError, match="01-a.md"):
        load_course(course_dir)


def test_quiz_answer_out_of_range_is_rejected(course_dir: Path) -> None:
    _write(
        course_dir / "chapters" / "01-intro" / "quiz.yaml",
        "questions:\n  - id: q\n    type: single\n    question: Q\n"
        "    choices: [a, b]\n    answer: [2]\n    explanation: e\n",
    )
    with pytest.raises(ContentError, match="answer pointe hors de la liste choices"):
        load_course(course_dir)


def test_missing_chapter_dir_is_reported(course_dir: Path) -> None:
    _write(course_dir / "course.yaml", _course_yaml("[01-intro, 02-absent]"))
    with pytest.raises(ContentError, match="02-absent"):
        load_course(course_dir)


def test_available_course_needs_a_written_chapter(course_dir: Path) -> None:
    _write(course_dir / "course.yaml", _course_yaml("[{soon: A}]"))
    with pytest.raises(ContentError, match="au moins un chapitre"):
        load_course(course_dir)
    _write(course_dir / "course.yaml", _course_yaml("[{soon: A}]", status="soon"))
    assert load_course(course_dir).chapters == []


def test_chapter_listed_twice_is_rejected(course_dir: Path) -> None:
    _write(course_dir / "course.yaml", _course_yaml("[01-intro, 01-intro]"))
    with pytest.raises(ContentError, match="plusieurs modules"):
        load_course(course_dir)


def test_not_contains_without_exit_code_is_rejected(course_dir: Path) -> None:
    step = course_dir / "chapters" / "01-intro" / "steps" / "01-a.md"
    step.write_text(
        "---\ntitle: A\npoints: 5\nchecks:\n  - name: ok\n    run: 'true'\n"
        "    expect:\n      not_contains: x\n---\nA\n",
        encoding="utf-8",
    )
    with pytest.raises(ContentError, match="exit_code"):
        load_course(course_dir)


def test_theory_only_chapter_needs_a_quiz(course_dir: Path) -> None:
    chapter = course_dir / "chapters" / "01-intro"
    (chapter / "steps" / "01-a.md").unlink()
    with pytest.raises(ContentError, match="doit avoir un quiz"):
        load_course(course_dir)
    _write(
        chapter / "quiz.yaml",
        "questions:\n  - id: q\n    type: single\n    question: Q\n"
        "    choices: [a, b]\n    answer: [0]\n    explanation: e\n",
    )
    loaded = load_course(course_dir).chapters[0]
    assert loaded.steps == [] and loaded.practice_points == 0


def test_codespaces_est_facultatif_et_sa_note_demande_le_drapeau(course_dir: Path) -> None:
    assert load_course(course_dir).codespaces is False
    yaml = _course_yaml("[01-intro]").replace("modules:", "codespaces_note: Lent\nmodules:")
    _write(course_dir / "course.yaml", yaml)
    with pytest.raises(ContentError, match="codespaces_note sans codespaces"):
        load_course(course_dir)
    _write(course_dir / "course.yaml", yaml.replace("modules:", "codespaces: true\nmodules:"))
    course = load_course(course_dir)
    assert course.codespaces and course.codespaces_note == "Lent"


def test_cours_compatibles_codespaces() -> None:
    # Docker (configuration du démon) et Linux (systemd) demandent une vraie VM
    catalog = load_catalog(get_settings().courses_dir)
    assert {c.id for c in catalog.values() if c.codespaces} == {
        "kubernetes-cka", "terraform-iac", "devsecops", "cicd-github-actions", "git", "observabilite", "vault", "reseau", "sre",
    }
