"""Charge et valide les cours depuis le dossier courses/.

Arborescence attendue :

    courses/<cours>/course.yaml
    courses/<cours>/chapters/<chapitre>/chapter.yaml
    courses/<cours>/chapters/<chapitre>/theory.md
    courses/<cours>/chapters/<chapitre>/steps/NN-<etape>.md
    courses/<cours>/chapters/<chapitre>/quiz.yaml      (optionnel)
    courses/blog/<article>.md                          (le blog, optionnel)
"""

from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path
from typing import Any

import frontmatter
import yaml
from pydantic import BaseModel, ValidationError

from app.config import get_settings
from app.content.models import (
    Article,
    ArticleMeta,
    Chapter,
    ChapterMeta,
    Course,
    CourseMeta,
    Glossary,
    Module,
    Quiz,
    SoonChapter,
    Step,
    StepMeta,
)


class ContentError(Exception):
    """Erreur de contenu, toujours rattachée au fichier fautif."""

    def __init__(self, path: Path, message: str) -> None:
        super().__init__(f"{path}: {message}")
        self.path = path


def _read_yaml(path: Path) -> Any:
    if not path.is_file():
        raise ContentError(path, "fichier introuvable")
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as exc:
        raise ContentError(path, f"YAML invalide : {exc}") from exc


def _validate[M: BaseModel](model: type[M], data: Any, path: Path) -> M:
    try:
        return model.model_validate(data)
    except ValidationError as exc:
        raise ContentError(path, str(exc)) from exc


def _load_step(path: Path) -> Step:
    try:
        post = frontmatter.loads(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise ContentError(path, f"en-tête YAML invalide : {exc}") from exc
    meta = _validate(StepMeta, post.metadata, path)
    if not post.content.strip():
        raise ContentError(path, "la consigne (corps du fichier) est vide")
    return Step(id=path.stem, body=post.content.strip(), **meta.model_dump())


def load_chapter(directory: Path, mission: bool = False) -> Chapter:
    meta = _validate(ChapterMeta, _read_yaml(directory / "chapter.yaml"), directory / "chapter.yaml")

    theory_path = directory / "theory.md"
    if not theory_path.is_file():
        raise ContentError(theory_path, "fichier introuvable")

    step_paths = sorted((directory / "steps").glob("*.md"))
    quiz_path = directory / "quiz.yaml"
    quiz = _validate(Quiz, _read_yaml(quiz_path), quiz_path) if quiz_path.exists() else Quiz()
    # Un chapitre de théorie pure (ex. « Anatomie de Docker ») peut se passer
    # d'étapes, mais il doit toujours y avoir quelque chose à faire : un quiz.
    if not step_paths and not quiz.questions:
        raise ContentError(directory, "un chapitre sans étape (steps/*.md) doit avoir un quiz")

    corrige_path = directory / "corrige.md"
    corrige = corrige_path.read_text(encoding="utf-8").strip() if corrige_path.is_file() else None
    # Un corrigé pour un projet final ; pour chaque jalon d'une mise en situation, c'est le débrief
    if corrige is not None and not (meta.projet or mission):
        raise ContentError(corrige_path, "un corrigé n'existe que pour un projet final (projet: true)")

    return Chapter(
        id=directory.name,
        theory=theory_path.read_text(encoding="utf-8").strip(),
        corrige=corrige,
        steps=[_load_step(path) for path in step_paths],
        quiz=quiz.questions,
        **meta.model_dump(),
    )


def load_course(directory: Path) -> Course:
    meta_path = directory / "course.yaml"
    meta = _validate(CourseMeta, _read_yaml(meta_path), meta_path)
    modules = []
    for number, module_meta in enumerate(meta.modules, start=meta.first_module):
        entries: list[Chapter | SoonChapter] = []
        for entry in module_meta.chapters:
            if isinstance(entry, SoonChapter):
                entries.append(entry)
                continue
            chapter_dir = directory / "chapters" / entry
            if not chapter_dir.is_dir():
                raise ContentError(meta_path, f"chapitre '{entry}' listé mais dossier absent")
            entries.append(load_chapter(chapter_dir, mission=meta.kind == "mission"))
        modules.append(
            Module(
                number=number,
                title=module_meta.title,
                description=module_meta.description,
                entries=entries,
            )
        )
    return Course(id=directory.name, modules=modules, **meta.model_dump(exclude={"modules"}))


def load_catalog(courses_dir: Path) -> dict[str, Course]:
    if not courses_dir.is_dir():
        raise ContentError(courses_dir, "dossier des cours introuvable")
    catalog = {
        directory.name: load_course(directory)
        for directory in sorted(courses_dir.iterdir())
        if (directory / "course.yaml").is_file()
    }
    for course in catalog.values():
        inconnus = [c for c in (course.mission.prerequis if course.mission else []) if c not in catalog]
        if inconnus:
            raise ContentError(courses_dir / course.id / "course.yaml", f"cours prérequis inconnus : {', '.join(inconnus)}")
    return catalog


@lru_cache
def get_catalog() -> dict[str, Course]:
    """Catalogue chargé une seule fois au démarrage de l'API."""
    return load_catalog(get_settings().courses_dir)


def load_glossary(courses_dir: Path, catalog: dict[str, Course]) -> Glossary:
    """courses/glossaire.yaml : optionnel. Chaque renvoi « see » doit viser un chapitre existant."""
    path = courses_dir / "glossaire.yaml"
    if not path.exists():
        return Glossary(entries=[])
    glossary = _validate(Glossary, _read_yaml(path), path)
    for entry in glossary.entries:
        if entry.see is None:
            continue
        course_id, _, chapter_id = entry.see.partition("/")
        course = catalog.get(course_id)
        if course is None or course.chapter(chapter_id) is None:
            raise ContentError(path, f"{entry.id} : renvoi vers un chapitre inconnu ({entry.see})")
    return glossary


@lru_cache
def get_glossary() -> Glossary:
    return load_glossary(get_settings().courses_dir, get_catalog())


def load_blog(courses_dir: Path, catalog: dict[str, Course]) -> list[Article]:
    """courses/blog/*.md : un article par fichier, le plus récent d'abord.

    Le nom du fichier donne l'adresse de l'article (/blog/<nom>) ; le cours et le
    chapitre cités doivent exister.
    """
    directory = courses_dir / "blog"
    if not directory.is_dir():
        return []
    articles = []
    for path in sorted(directory.glob("*.md")):
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", path.stem):
            raise ContentError(path, "nom de fichier : minuscules, chiffres et tirets seulement")
        post = frontmatter.loads(path.read_text(encoding="utf-8"))
        meta = _validate(ArticleMeta, post.metadata, path)
        course = catalog.get(meta.cours)
        if course is None:
            raise ContentError(path, f"cours inconnu : {meta.cours}")
        if meta.chapitre and course.chapter(meta.chapitre) is None:
            raise ContentError(path, f"chapitre inconnu dans {meta.cours} : {meta.chapitre}")
        words = len(re.findall(r"\w+", post.content))
        article = _validate(
            Article,
            {**meta.model_dump(), "slug": path.stem, "body": post.content.strip(), "minutes": max(1, round(words / 200))},
            path,
        )
        articles.append(article)
    return sorted(articles, key=lambda a: (a.date, a.slug), reverse=True)


@lru_cache
def get_blog() -> list[Article]:
    return load_blog(get_settings().courses_dir, get_catalog())

