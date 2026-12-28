"""Recherche plein texte dans les cours (titres, théorie, étapes, commandes) et le blog.

Le catalogue est petit et change seulement au déploiement : un index en
mémoire, construit une fois, suffit largement (pas besoin d'Elasticsearch).
"""

import re
import unicodedata
from dataclasses import dataclass
from functools import lru_cache

from app.content.loader import get_blog, get_catalog


def _fold(char: str) -> str:
    """Un caractère sans accent et en minuscule, toujours de longueur 1."""
    base = unicodedata.normalize("NFKD", char)[0].lower()
    return base if len(base) == 1 else char.lower()


def normalize(text: str) -> str:
    """« Déboguer » et « deboguer » doivent se trouver mutuellement.
    Garde la même longueur que le texte d'origine (pour découper les extraits)."""
    return "".join(_fold(c) for c in text)


_MARKDOWN = re.compile(r"```[\w-]*|[#*`>|]|\[([^\]]*)\]\([^)]*\)")


def plain(markdown: str) -> str:
    text = _MARKDOWN.sub(lambda m: m.group(1) or " ", markdown)
    return re.sub(r"\s+", " ", text).strip()


@dataclass(frozen=True)
class SearchDoc:
    course_id: str
    course_title: str
    chapter_id: str
    chapter_number: int
    chapter_title: str
    kind: str  # "chapitre" | "essentiel" | "etape" | "article" (blog : chapter_id porte le slug)
    anchor: str  # ancre dans la page du chapitre
    title: str
    text: str
    title_norm: str
    text_norm: str


def _doc(course, chapter, kind: str, anchor: str, title: str, text: str) -> SearchDoc:
    text = plain(text)
    return SearchDoc(
        course_id=course.id,
        course_title=course.title,
        chapter_id=chapter.id,
        chapter_number=chapter.number,
        chapter_title=chapter.title,
        kind=kind,
        anchor=anchor,
        title=title,
        text=text,
        title_norm=normalize(title),
        text_norm=normalize(text),
    )


@lru_cache
def get_index() -> tuple[SearchDoc, ...]:
    docs = []
    for course in get_catalog().values():
        for chapter in course.chapters:
            docs.append(_doc(course, chapter, "chapitre", "", chapter.title, " ".join(chapter.objectives)))
            docs.append(_doc(course, chapter, "essentiel", "essentiel", "L'essentiel", chapter.theory))
            for index, step in enumerate(chapter.steps, start=1):
                text = " ".join([step.body, *step.hints, *(c.name for c in step.checks)])
                docs.append(_doc(course, chapter, "etape", f"step-{step.id}", f"{index}. {step.title}", text))
    catalog = get_catalog()
    for article in get_blog():
        text = plain(" ".join([article.resume, article.symptome or "", *article.tags, article.body]))
        docs.append(
            SearchDoc(
                course_id=article.cours,
                course_title=catalog[article.cours].title,
                chapter_id=article.slug,
                chapter_number=0,
                chapter_title=article.title,
                kind="article",
                anchor="",
                title=article.title,
                text=text,
                title_norm=normalize(article.title),
                text_norm=normalize(text),
            )
        )
    return tuple(docs)


def _snippet(doc: SearchDoc, terms: list[str], width: int = 160) -> str:
    positions = [doc.text_norm.find(t) for t in terms if doc.text_norm.find(t) >= 0]
    if not positions:
        return doc.text[:width] + ("…" if len(doc.text) > width else "")
    start = max(0, min(positions) - width // 3)
    end = min(len(doc.text), start + width)
    return ("…" if start > 0 else "") + doc.text[start:end].strip() + ("…" if end < len(doc.text) else "")


def search(query: str, limit: int = 12) -> list[tuple[SearchDoc, str]]:
    terms = [t for t in normalize(query).split() if len(t) >= 2]
    if not terms:
        return []
    scored = []
    for doc in get_index():
        # Tous les mots doivent apparaître (ET logique), dans le titre ou le texte
        if not all(t in doc.title_norm or t in doc.text_norm for t in terms):
            continue
        score = sum(10 * doc.title_norm.count(t) + min(doc.text_norm.count(t), 5) for t in terms)
        score += {"chapitre": 3, "article": 2, "etape": 1, "essentiel": 0}[doc.kind]
        scored.append((score, doc))
    scored.sort(key=lambda item: (-item[0], item[1].chapter_number))
    return [(doc, _snippet(doc, terms)) for _, doc in scored[:limit]]
