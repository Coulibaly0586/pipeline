import time
from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete, select

from app.db import _sessionmaker
from app.news import SOURCES, NewsItem, NewsSourceState, classify, clean, fetch_all, next_run, parse_feed

NOW = datetime.now(UTC)
RFC = "%a, %d %b %Y %H:%M:%S +0000"


def rss(*items: tuple[str, str, str]) -> bytes:
    body = "".join(
        f"<item><title>{t}</title><link>{u}</link><pubDate>{(NOW - timedelta(days=d)).strftime(RFC)}</pubDate>"
        f"<description>&lt;p&gt;Résumé de {t}&lt;/p&gt;</description></item>"
        for t, u, d in [(t, u, int(d)) for t, u, d in items]
    )
    return f'<?xml version="1.0"?><rss version="2.0"><channel><title>x</title>{body}</channel></rss>'.encode()


ATOM = f"""<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom"><title>Blog</title>
  <entry><title type="html">Terraform 2.0 &amp;amp; OpenTofu</title>
    <link rel="self" href="https://ex.org/self"/><link rel="alternate" href="https://ex.org/tf2"/>
    <updated>{NOW.isoformat()}</updated><summary>Infrastructure as code news</summary></entry>
</feed>""".encode()


def test_parse_rss_and_atom() -> None:
    [item] = parse_feed(rss(("Kubernetes v2.0 released", "https://k8s.io/a", "1")))
    assert item["title"] == "Kubernetes v2.0 released" and item["url"] == "https://k8s.io/a"
    assert item["summary"] == "Résumé de Kubernetes v2.0 released"  # HTML retiré
    assert item["published_at"].tzinfo is None  # UTC naïf, comme le reste de la base
    [entry] = parse_feed(ATOM)
    assert entry["url"] == "https://ex.org/tf2"  # le lien « alternate », pas « self »
    assert entry["title"] == "Terraform 2.0 & OpenTofu"


def test_xml_bombs_are_refused() -> None:
    bomb = b'<?xml version="1.0"?><!DOCTYPE r [<!ENTITY a "aaaa"><!ENTITY b "&a;&a;&a;">]><rss>&b;</rss>'
    with pytest.raises(Exception):  # defusedxml refuse les entités
        parse_feed(bomb)


def test_classify_in_french_themes() -> None:
    assert classify("Kubernetes 1.36: Gateway API GA") == ["Kubernetes"]
    assert "Sécurité" in classify("Critical CVE-2026-1234 in runc container runtime")
    assert "Conteneurs" in classify("Critical CVE-2026-1234 in runc container runtime")
    assert "Infrastructure as code" in classify("OpenTofu 1.12 brings new state encryption")
    assert classify("Recette de la bûche de Noël") == []


def test_clean_truncates_on_a_word() -> None:
    text = clean("<b>mot</b> " * 100, 30)
    assert len(text) <= 30 and text.endswith("…") and "<" not in text


def test_next_run_is_tomorrow_morning_in_paris() -> None:
    paris = ZoneInfo("Europe/Paris")
    after = datetime(2026, 12, 25, 7, 0, tzinfo=paris)  # 7 h passées : demain 6 h
    assert next_run(after, "06:00", paris) == datetime(2026, 12, 26, 6, 0, tzinfo=paris)
    before = datetime(2026, 12, 25, 5, 0, tzinfo=paris)
    assert next_run(before, "06:00", paris) == datetime(2026, 12, 25, 6, 0, tzinfo=paris)


def _feeds(responses: dict[str, httpx.Response]) -> httpx.Client:
    def handler(request: httpx.Request) -> httpx.Response:
        return responses.get(str(request.url), httpx.Response(404))

    return httpx.Client(transport=httpx.MockTransport(handler))


@pytest.fixture
def clean_news():
    with _sessionmaker()() as session:
        session.execute(delete(NewsItem))
        session.execute(delete(NewsSourceState))
        session.commit()
        yield session


def test_fetch_dedupes_filters_and_respects_http_cache(clean_news) -> None:
    kube = next(s for s in SOURCES if s.id == "kubernetes")
    generic = next(s for s in SOURCES if s.filtered)
    responses = {
        kube.url: httpx.Response(200, content=rss(
            ("Kubernetes release", "https://k8s.io/1", "1"), ("Kubernetes release", "https://k8s.io/1", "1"),
            ("Ancien article", "https://k8s.io/old", "400"),
        ), headers={"ETag": '"v1"'}),
        generic.url: httpx.Response(200, content=rss(
            ("Les marchés financiers", "https://ex.org/finance", "1"),
            ("A new Terraform provider", "https://ex.org/tf", "1"),
        )),
    }
    with _feeds(responses) as client:
        report = fetch_all(clean_news, client)
    assert report[kube.id] == 1  # doublon ignoré, article de plus de 90 jours ignoré
    assert report[generic.id] == 1  # source généraliste : seulement le sujet DevOps
    urls = set(clean_news.scalars(select(NewsItem.url)))
    assert urls == {"https://k8s.io/1", "https://ex.org/tf"}
    assert clean_news.get(NewsSourceState, kube.id).etag == '"v1"'

    # 2e passage : le site répond 304 si on envoie l'ETag ; une source cassée n'arrête rien
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen[str(request.url)] = request.headers.get("if-none-match")
        if str(request.url) == kube.url:
            return httpx.Response(304)
        return httpx.Response(200, content=b"<html>pas un flux</html>")

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        report = fetch_all(clean_news, client)
    assert seen[kube.url] == '"v1"' and report[kube.id] == 0
    assert clean_news.get(NewsSourceState, kube.id).last_status == "inchangé"
    assert clean_news.get(NewsSourceState, generic.id).last_status.startswith("ok")


def test_news_api_filters_by_theme_and_source(client: TestClient, clean_news) -> None:
    for i, (title, tags, source) in enumerate([
        ("Kubernetes 2.0", ["Kubernetes"], "kubernetes"),
        ("CVE dans runc", ["Sécurité", "Conteneurs"], "github-security"),
        ("Nouvelle faille Docker", ["Sécurité", "Conteneurs"], "rel-moby"),
    ]):
        clean_news.add(NewsItem(source=source, title=title, url=f"https://ex.org/{i}", summary="", tags=tags,
                                published_at=datetime(2026, 12, 20 + i)))
    clean_news.commit()

    page = client.get("/api/news").json()
    assert [i["title"] for i in page["items"]] == ["Nouvelle faille Docker", "CVE dans runc", "Kubernetes 2.0"]
    assert page["tags"][0] == {"tag": "Sécurité", "count": 2}
    assert page["items"][0]["source_name"] == "Docker Engine"
    assert len(page["sources"]) == len(SOURCES)

    securite = client.get("/api/news", params={"tag": "Sécurité"}).json()
    assert securite["total"] == 2
    docker = client.get("/api/news", params={"tag": "Sécurité", "source": "rel-moby"}).json()
    assert [i["title"] for i in docker["items"]] == ["Nouvelle faille Docker"]


def test_release_feeds_keep_only_stable_versions(clean_news) -> None:
    kube = next(s for s in SOURCES if s.id == "rel-kubernetes")
    atom = "".join(
        f'<entry><title>{t}</title><link rel="alternate" href="https://github.com/k/{i}"/>'
        f"<updated>{NOW.isoformat()}</updated></entry>"
        for i, t in enumerate(["v1.38.0", "v1.38.0-rc.1", "client/v0.6.4"])
    )
    feed = f'<feed xmlns="http://www.w3.org/2005/Atom">{atom}</feed>'.encode()
    with _feeds({kube.url: httpx.Response(200, content=feed)}) as client:
        assert fetch_all(clean_news, client)[kube.id] == 1
    item = clean_news.scalars(select(NewsItem).where(NewsItem.source == kube.id)).one()
    assert item.title == "Kubernetes v1.38.0" and item.tags[0] == "Kubernetes"


def test_generic_sources_need_a_devops_technology(clean_news) -> None:
    cert = next(s for s in SOURCES if s.id == "cert-fr")
    feed = rss(("Vulnérabilité dans les produits Apple", "https://cert.fr/1", "1"),
               ("Vulnérabilité dans le noyau Linux", "https://cert.fr/2", "1"))
    with _feeds({cert.url: httpx.Response(200, content=feed)}) as client:
        assert fetch_all(clean_news, client)[cert.id] == 1  # « sécurité » seule ne suffit pas


def test_healthcheck_du_planificateur(tmp_path, monkeypatch) -> None:
    import app.news as news

    monkeypatch.setattr(news, "HEARTBEAT", tmp_path / "battement")
    assert not news.healthy()  # jamais tourné
    news.beat()
    assert news.healthy()
    assert not news.healthy(now=time.time() + news.HEARTBEAT_MAX_AGE + 1)  # planificateur figé
