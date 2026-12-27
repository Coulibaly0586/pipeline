"""Actualités DevOps et DevSecOps (collectées chaque matin par `python -m app.news schedule`)."""

from collections import Counter
from datetime import UTC
from typing import Annotated

from fastapi import APIRouter, Query
from sqlalchemy import func, select

from app.auth import SessionDep
from app.news import SOURCES, NewsItem, NewsSourceState
from app.schemas import NewsItemOut, NewsPage, NewsSourceOut, NewsTagCount

router = APIRouter(prefix="/api/news", tags=["actualités"])

PAGE_SIZE = 30
_NAMES = {s.id: s for s in SOURCES}


@router.get("")
def list_news(
    session: SessionDep,
    tag: Annotated[str | None, Query(max_length=50)] = None,
    source: Annotated[str | None, Query(max_length=50)] = None,
    page: Annotated[int, Query(ge=1, le=100)] = 1,
) -> NewsPage:
    rows = session.scalars(select(NewsItem).where(NewsItem.hidden.is_(False)).order_by(NewsItem.published_at.desc(), NewsItem.id.desc())).all()
    # Les thèmes sont comptés sur la source choisie, avant le filtre de thème
    scoped = [r for r in rows if source is None or r.source == source]
    counts = Counter(t for r in scoped for t in r.tags)
    selected = [r for r in scoped if tag is None or tag in r.tags]

    start = (page - 1) * PAGE_SIZE
    last = session.scalar(select(func.max(NewsSourceState.last_run)))
    return NewsPage(
        items=[
            NewsItemOut(
                id=r.id,
                title=r.title,
                url=r.url,
                summary=r.summary,
                resume_fr=r.resume_fr,
                source=r.source,
                source_name=_NAMES[r.source].name if r.source in _NAMES else r.source,
                lang=r.lang,
                tags=r.tags,
                published_at=r.published_at.replace(tzinfo=UTC),
            )
            for r in selected[start : start + PAGE_SIZE]
        ],
        total=len(selected),
        page=page,
        pages=max(1, -(-len(selected) // PAGE_SIZE)),
        tags=[NewsTagCount(tag=t, count=c) for t, c in counts.most_common()],
        sources=[NewsSourceOut(id=s.id, name=s.name, lang=s.lang) for s in SOURCES],
        last_update=last.replace(tzinfo=UTC) if last else None,
    )
