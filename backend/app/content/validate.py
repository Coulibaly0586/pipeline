"""Valide tous les cours : `python -m app.content.validate` (utilisé en CI)."""

import sys

from app.config import get_settings
from app.content.loader import ContentError, load_blog, load_catalog, load_glossary


def main() -> int:
    # La console Windows n'est pas en UTF-8 par défaut.
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    courses_dir = get_settings().courses_dir
    try:
        catalog = load_catalog(courses_dir)
    except ContentError as exc:
        print(f"❌ Contenu invalide\n{exc}", file=sys.stderr)
        return 1

    for course in catalog.values():
        print(
            f"✅ {course.id} - {course.title} [{course.status}] : {len(course.modules)} modules, "
            f"{len(course.chapters)}/{course.total_entries} chapitres rédigés"
        )
        for chapter in course.chapters:
            checks = sum(len(step.checks) for step in chapter.steps)
            print(
                f"   {chapter.number:02d} {chapter.id} : {len(chapter.steps)} étapes, "
                f"{checks} vérifications, {len(chapter.quiz)} questions, "
                f"{chapter.practice_points} + {chapter.quiz_points} points"
            )
    try:
        glossary = load_glossary(courses_dir, catalog)
    except ContentError as exc:
        print(f"❌ Glossaire invalide\n{exc}", file=sys.stderr)
        return 1
    print(f"✅ glossaire : {len(glossary.entries)} termes")
    try:
        blog = load_blog(courses_dir, catalog)
    except ContentError as exc:
        print(f"❌ Article de blog invalide\n{exc}", file=sys.stderr)
        return 1
    print(f"✅ blog : {len(blog)} articles ({sum(a.type == 'erreur' for a in blog)} erreurs, {sum(a.type == 'conseil' for a in blog)} conseils)")
    missions = sum(c.kind == "mission" for c in catalog.values())
    print(f"{len(catalog) - missions} cours et {missions} mise(s) en situation valides dans {courses_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
