"""Le blog : des erreurs et des conseils du terrain, publics et sans compte.

Les articles sont du contenu versionné (courses/blog/*.md), chargés au démarrage
comme les cours : pas de base de données, pas d'interface d'édition.
"""

from datetime import date
from typing import Literal

from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel

from app.content.loader import get_blog, get_catalog
from app.content.models import Article
from app.search import normalize

router = APIRouter(prefix="/api/blog", tags=["blog"])


class ArticleSummary(BaseModel):
    slug: str
    title: str
    date: date
    type: Literal["erreur", "conseil"]
    resume: str
    cours: str
    cours_title: str
    icon: str
    chapitre: str | None
    chapitre_title: str | None
    tags: list[str]
    auteur: str
    raconte_par: str | None
    minutes: int


class ArticleDetail(ArticleSummary):
    symptome: str | None
    body: str
    autres: list[ArticleSummary]  # d'autres articles du même cours


class BlogCourse(BaseModel):
    id: str
    title: str
    icon: str
    articles: int


class BlogList(BaseModel):
    articles: list[ArticleSummary]
    cours: list[BlogCourse]  # les cours qui ont au moins un article (pour le filtre)


def _summary(article: Article) -> ArticleSummary:
    course = get_catalog()[article.cours]
    chapter = course.chapter(article.chapitre) if article.chapitre else None
    return ArticleSummary(
        slug=article.slug,
        title=article.title,
        date=article.date,
        type=article.type,
        resume=article.resume,
        cours=course.id,
        cours_title=course.title,
        icon=course.icon,
        chapitre=chapter.id if chapter else None,
        chapitre_title=chapter.title if chapter else None,
        tags=article.tags,
        auteur=article.auteur,
        raconte_par=article.raconte_par,
        minutes=article.minutes,
    )


def _matches(article: Article, terms: list[str]) -> bool:
    text = normalize(" ".join([article.title, article.resume, article.symptome or "", *article.tags, article.body]))
    return all(t in text for t in terms)


@router.get("")
def list_articles(
    type: Literal["erreur", "conseil"] | None = None,  # noqa: A002 (le nom du filtre dans l'URL)
    cours: str | None = None,
    chapitre: str | None = None,
    q: str | None = Query(None, max_length=100),
) -> BlogList:
    articles = get_blog()
    catalog = get_catalog()
    counts: dict[str, int] = {}
    for article in articles:
        counts[article.cours] = counts.get(article.cours, 0) + 1
    terms = [t for t in normalize(q or "").split() if len(t) >= 2]
    selected = [
        a
        for a in articles
        if (type is None or a.type == type)
        and (cours is None or a.cours == cours)
        and (chapitre is None or a.chapitre == chapitre)
        and (not terms or _matches(a, terms))
    ]
    return BlogList(
        articles=[_summary(a) for a in selected],
        cours=[
            BlogCourse(id=c, title=catalog[c].title, icon=catalog[c].icon, articles=n)
            for c, n in sorted(counts.items(), key=lambda item: catalog[item[0]].title)
        ],
    )


@router.get("/{slug}")
def get_article(slug: str) -> ArticleDetail:
    articles = get_blog()
    article = next((a for a in articles if a.slug == slug), None)
    if article is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Article introuvable")
    autres = [_summary(a) for a in articles if a.cours == article.cours and a.slug != slug][:3]
    return ArticleDetail(**_summary(article).model_dump(), symptome=article.symptome, body=article.body, autres=autres)
