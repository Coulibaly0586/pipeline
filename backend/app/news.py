"""Actualités DevOps et DevSecOps, collectées chaque matin depuis des flux RSS officiels.

Pourquoi des flux RSS et pas du « scraping » de pages : ils sont publiés pour
être lus par des programmes (c'est légal et prévu), ils ne cassent pas quand
un site change de mise en page, et on ne télécharge qu'un petit fichier.

Politesse envers les sites :
  - un seul passage par jour et par source ;
  - en-têtes If-None-Match / If-Modified-Since : un flux inchangé n'est pas
    retéléchargé (réponse 304) ;
  - un User-Agent qui dit qui nous sommes.

    python -m app.news fetch                 # collecte maintenant
    python -m app.news schedule              # collecte chaque matin à 6 h (Paris)
"""

from __future__ import annotations

import argparse
import html
import logging
import os
import re
import tempfile
import time
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from email.utils import parsedate_to_datetime
from pathlib import Path
from xml.etree.ElementTree import Element
from zoneinfo import ZoneInfo

import httpx
from defusedxml import ElementTree
from sqlalchemy import JSON, Boolean, DateTime, Integer, String, Text, false, select
from sqlalchemy.orm import Mapped, Session, mapped_column

from app.db import Base
from app.timeutil import utcnow

log = logging.getLogger("pipeline.news")
USER_AGENT = "PipelineNews/1.0 (+https://github.com/Coulibaly0586/pipeline)"
KEEP_DAYS = 90
MAX_PER_SOURCE = 30  # les N articles les plus récents de chaque flux
CONTENT_FOR_SUMMARY = 6000  # caractères du flux donnés au résumé en français


# ---------------------------------------------------------------- sources


@dataclass(frozen=True)
class Source:
    id: str
    name: str
    url: str
    lang: str = "en"
    # Source généraliste : on ne garde que les articles qui touchent une technologie DevOps
    filtered: bool = False
    # Flux de versions GitHub : seulement les versions stables, titre « Outil vX.Y.Z »
    release: bool = False
    tags: tuple[str, ...] = ()
    ignore: str = ""  # titres à écarter (expression régulière), propre à une source


def _release(repo: str, name: str, *tags: str, ignore: str = "") -> Source:
    return Source(
        f"rel-{repo.split('/')[1]}", name, f"https://github.com/{repo}/releases.atom",
        release=True, tags=tags, ignore=ignore,
    )


SOURCES = [
    # Projets et éditeurs de l'écosystème
    # (CNCF, Docker, OpenSSF et CISA bloquent les clients automatisés : on respecte ce choix)
    Source("kubernetes", "Kubernetes", "https://kubernetes.io/feed.xml"),
    Source("github-changelog", "GitHub Changelog", "https://github.blog/changelog/feed/"),
    Source("gitlab", "GitLab", "https://about.gitlab.com/atom.xml"),
    Source("hashicorp", "HashiCorp", "https://www.hashicorp.com/blog/feed.xml"),
    Source("opentofu", "OpenTofu", "https://opentofu.org/blog/rss.xml"),
    Source("aws-devops", "AWS DevOps", "https://aws.amazon.com/blogs/devops/feed/"),
    Source("prometheus", "Prometheus", "https://prometheus.io/blog/feed.xml"),
    Source("grafana", "Grafana", "https://grafana.com/blog/index.xml"),
    Source("redhat", "Red Hat", "https://www.redhat.com/en/rss/blog", filtered=True),
    # Sécurité de la chaîne logicielle
    Source("github-security", "GitHub Security", "https://github.blog/security/feed/"),
    Source("snyk", "Snyk", "https://snyk.io/blog/feed/"),
    Source("gitguardian", "GitGuardian", "https://blog.gitguardian.com/rss/"),
    Source("cert-fr", "CERT-FR (ANSSI)", "https://www.cert.ssi.gouv.fr/avis/feed/", lang="fr", filtered=True),
    # Actualité du métier
    Source("thenewstack", "The New Stack", "https://thenewstack.io/feed/", filtered=True),
    Source("devops-com", "DevOps.com", "https://devops.com/feed/"),
    Source("lemagit", "LeMagIT", "https://www.lemagit.fr/rss/ContentSyndication.xml", lang="fr", filtered=True),
    # Nouvelles versions des outils (flux officiels des dépôts GitHub)
    _release("kubernetes/kubernetes", "Kubernetes", "Kubernetes"),
    _release("moby/moby", "Docker Engine", "Conteneurs"),
    _release("hashicorp/terraform", "Terraform", "Infrastructure as code"),
    _release("opentofu/opentofu", "OpenTofu", "Infrastructure as code"),
    _release("ansible/ansible", "Ansible", "Infrastructure as code"),
    _release("helm/helm", "Helm", "Kubernetes"),
    _release("argoproj/argo-cd", "Argo CD", "CI/CD", "Kubernetes"),
    _release("aquasecurity/trivy", "Trivy", "Sécurité"),
    # Les étiquettes v0.3xx.y sont les versions du module Go, pas des versions de Prometheus
    _release("prometheus/prometheus", "Prometheus", "Observabilité", ignore=r"^v0\."),
]

# Une version stable : « v1.38.0 », « Helm v4.3.3 », « 3.17.0 / 2026-12-10 » (pas de rc, beta, client/…)
STABLE_VERSION = re.compile(r"^(?:[A-Za-z]+ )?v?\d+\.\d+(?:\.\d+)?(?: / \d{4}-\d{2}-\d{2})?$")

# ---------------------------------------------------------------- thèmes (en français)

TAGS: list[tuple[str, re.Pattern[str]]] = [
    (tag, re.compile(pattern, re.IGNORECASE))
    for tag, pattern in [
        ("Kubernetes", r"\b(kubernetes|k8s|kubectl|helm|kubelet|etcd|k3s|openshift|gateway api)\b"),
        ("Conteneurs", r"\b(docker|container|conteneur|podman|containerd|oci image|buildkit)\w*"),
        ("CI/CD", r"\b(ci/cd|ci ?cd|github actions|gitlab ci|pipeline|jenkins|argo ?cd|flux ?cd|gitops|déploiement continu|continuous (delivery|deployment|integration))\b"),
        ("Infrastructure as code", r"\b(terraform|opentofu|ansible|pulumi|infrastructure as code|iac|crossplane|cloudformation)\b"),
        ("Sécurité", r"\b(security|sécurité|vulnerab\w*|cve-\d+|exploit\w*|malware|ransomware|supply chain|sbom|slsa|sigstore|cosign|secret\w*|zero[- ]day|patch\w*|devsecops|owasp|advisory|vulnérabilit\w*)\b"),
        ("Observabilité", r"\b(observability|observabilité|prometheus|grafana|opentelemetry|otel|monitoring|tracing|logs?|loki|alerting|slo)\b"),
        ("Cloud", r"\b(aws|azure|gcp|google cloud|cloud native|serverless|lambda|ec2|s3)\b"),
        ("Linux", r"\b(linux|kernel|noyau|systemd|debian|ubuntu|rhel|red hat enterprise linux|bash)\b"),
        ("Serveurs et bases", r"\b(nginx|apache|tomcat|postgres\w*|mysql|mariadb|mongodb|redis|node\.js|keycloak|openssl|openssh|haproxy|traefik|caddy|vault)\b"),
        ("IA et DevOps", r"\b(llms?|copilot|mcp|mlops|genai|agentic|ai agents?|ai-assisted|ia générative|intelligence artificielle)\b"),
    ]
]


GENERIC_TAGS = {"Sécurité", "IA et DevOps"}


def classify(text: str) -> list[str]:
    return [tag for tag, pattern in TAGS if pattern.search(text)]


# ---------------------------------------------------------------- modèles


class NewsItem(Base):
    __tablename__ = "news_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    source: Mapped[str] = mapped_column(String(50), index=True)
    title: Mapped[str] = mapped_column(String(500))
    url: Mapped[str] = mapped_column(String(1000), unique=True)
    summary: Mapped[str] = mapped_column(String(600), default="")
    # Résumé en français écrit par Claude pendant la collecte (None si la fonction est désactivée)
    resume_fr: Mapped[str | None] = mapped_column(Text, nullable=True)
    lang: Mapped[str] = mapped_column(String(5), default="en")
    tags: Mapped[list[str]] = mapped_column(JSON, default=list)
    published_at: Mapped[datetime] = mapped_column(DateTime, index=True)
    fetched_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    # Masqué depuis le backoffice : gardé en base pour ne pas revenir à la collecte suivante
    hidden: Mapped[bool] = mapped_column(Boolean, default=False, server_default=false())


class NewsSourceState(Base):
    """Cache HTTP par source (ETag / Last-Modified) et résultat du dernier passage."""

    __tablename__ = "news_sources"

    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    etag: Mapped[str | None] = mapped_column(String(300))
    last_modified: Mapped[str | None] = mapped_column(String(100))
    last_run: Mapped[datetime | None] = mapped_column(DateTime)
    last_status: Mapped[str | None] = mapped_column(String(100))


# ---------------------------------------------------------------- lecture des flux

_TAG_RE = re.compile(r"<[^>]+>")
_SPACES = re.compile(r"\s+")


def _local(element: Element) -> str:
    return element.tag.rsplit("}", 1)[-1]  # « {http://www.w3.org/2005/Atom}entry » -> « entry »


def _child(element: Element, *names: str) -> Element | None:
    return next((c for c in element if _local(c) in names), None)


def _text(element: Element | None) -> str:
    return "".join(element.itertext()).strip() if element is not None else ""


def clean(text: str, limit: int) -> str:
    """Texte brut : sans balises HTML, entités décodées, espaces normalisés, tronqué proprement."""
    plain = _SPACES.sub(" ", html.unescape(_TAG_RE.sub(" ", html.unescape(text)))).strip()
    if len(plain) <= limit:
        return plain
    return plain[: limit - 1].rsplit(" ", 1)[0] + "…"


def _date(raw: str) -> datetime | None:
    raw = raw.strip()
    if not raw:
        return None
    try:  # RSS : « Tue, 22 Dec 2026 10:30:00 +0000 »
        parsed = parsedate_to_datetime(raw)
    except (TypeError, ValueError):
        try:  # Atom : ISO 8601
            parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        except ValueError:
            return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=UTC)
    return parsed.astimezone(UTC).replace(tzinfo=None)


def parse_feed(content: bytes) -> list[dict]:
    """Articles d'un flux RSS 2.0 ou Atom : titre, lien, date, résumé."""
    root = ElementTree.fromstring(content)
    entries = [e for e in root.iter() if _local(e) in ("item", "entry")]
    articles = []
    for entry in entries:
        title = clean(_text(_child(entry, "title")), 500)
        link_el = _child(entry, "link")
        link = ""
        if link_el is not None:
            link = (link_el.get("href") or _text(link_el)).strip()
            # Atom : préférer le lien « alternate » quand il y en a plusieurs
            for candidate in entry:
                if _local(candidate) == "link" and candidate.get("rel", "alternate") == "alternate":
                    link = candidate.get("href", link)
                    break
        published = _date(_text(_child(entry, "pubDate", "published", "updated", "date")))
        raw = _text(_child(entry, "content", "description", "summary"))
        summary = clean(_text(_child(entry, "description", "summary", "content")), 280)
        if title and link.startswith(("https://", "http://")) and published:
            articles.append(
                {
                    "title": title,
                    "url": link,
                    "published_at": published,
                    "summary": summary,
                    # Texte plus long, seulement pour le résumé en français (pas enregistré)
                    "content": clean(raw, CONTENT_FOR_SUMMARY),
                }
            )
    return articles


# ---------------------------------------------------------------- collecte


def fetch_source(
    session: Session, client: httpx.Client, source: Source, resumes: SummaryBudget | None = None
) -> int:
    """Collecte une source ; renvoie le nombre d'articles ajoutés."""
    state = session.get(NewsSourceState, source.id) or NewsSourceState(id=source.id)
    session.add(state)
    headers = {"User-Agent": USER_AGENT, "Accept": "application/rss+xml, application/atom+xml, application/xml"}
    if state.etag:
        headers["If-None-Match"] = state.etag
    if state.last_modified:
        headers["If-Modified-Since"] = state.last_modified
    state.last_run = utcnow()
    try:
        response = client.get(source.url, headers=headers)
        if response.status_code == 304:
            state.last_status = "inchangé"
            return 0
        response.raise_for_status()
        articles = parse_feed(response.content)
    except (httpx.HTTPError, ElementTree.ParseError, ValueError) as exc:
        state.last_status = f"erreur : {type(exc).__name__}"[:100]
        log.warning("source en échec", extra={"fields": {"source": source.id, "error": str(exc)[:200]}})
        return 0

    state.etag = response.headers.get("etag")
    state.last_modified = response.headers.get("last-modified")
    cutoff = utcnow() - timedelta(days=KEEP_DAYS)
    recent = sorted((a for a in articles if a["published_at"] > cutoff), key=lambda a: a["published_at"], reverse=True)
    known = set(session.scalars(select(NewsItem.url).where(NewsItem.url.in_([a["url"] for a in recent]))))
    added = 0
    for article in recent[:MAX_PER_SOURCE]:
        if article["url"] in known:
            continue
        if source.ignore and re.search(source.ignore, article["title"]):
            continue
        if source.release:
            if not STABLE_VERSION.match(article["title"]):
                continue  # préversion (rc, beta) ou étiquette interne
            if not article["title"].startswith(source.name.split()[0]):
                article = {**article, "title": f"{source.name} {article['title']}"}
            article = {**article, "summary": f"Nouvelle version de {source.name}."}
        found = classify(f"{article['title']} {article['summary']}")
        tags = list(dict.fromkeys([*source.tags, *found]))
        # Source généraliste : il faut une technologie de l'écosystème, pas seulement
        # « sécurité » ou « IA » (sinon chaque avis de sécurité passerait)
        if source.filtered and not set(found) - GENERIC_TAGS:
            continue
        content = article.pop("content", "")
        resume = resumes.resumer(article["title"], content or article["summary"]) if resumes else None
        session.add(NewsItem(source=source.id, lang=source.lang, tags=tags, resume_fr=resume, **article))
        known.add(article["url"])
        added += 1
    state.last_status = f"ok : {added} nouveau(x)"
    return added


class SummaryBudget:
    """Le résumeur, avec un plafond d'appels par collecte (le coût reste borné)."""

    def __init__(self, resumer: Callable[[str, str], str | None], limit: int) -> None:
        self._resumer, self.left = resumer, limit

    def resumer(self, title: str, text: str) -> str | None:
        if self.left <= 0:
            return None
        self.left -= 1
        return self._resumer(title, text)


def fetch_all(
    session: Session, client: httpx.Client | None = None, resumes: SummaryBudget | None = None
) -> dict[str, int]:
    owns = client is None
    client = client or httpx.Client(timeout=20, follow_redirects=True)
    try:
        report = {}
        for source in SOURCES:
            report[source.id] = fetch_source(session, client, source, resumes)
            session.commit()
        # On ne garde que les 90 derniers jours
        old = session.scalars(select(NewsItem).where(NewsItem.published_at < utcnow() - timedelta(days=KEEP_DAYS)))
        for item in old:
            session.delete(item)
        session.commit()
        return report
    finally:
        if owns:
            client.close()


# ---------------------------------------------------------------- planification


def next_run(now: datetime, at: str, tz: ZoneInfo) -> datetime:
    """Prochaine occurrence de l'heure « HH:MM » dans le fuseau donné (now est aware)."""
    hour, minute = (int(x) for x in at.split(":"))
    local = now.astimezone(tz)
    target = local.replace(hour=hour, minute=minute, second=0, microsecond=0)
    if target <= local:
        target += timedelta(days=1)
    return target


HEARTBEAT = Path(tempfile.gettempdir()) / "pipeline-news-heartbeat"
HEARTBEAT_MAX_AGE = 26 * 3600  # une collecte par jour, plus une marge


def beat() -> None:
    """Le planificateur est vivant : date de dernière activité, lue par le healthcheck."""
    HEARTBEAT.write_text(datetime.now(UTC).isoformat(), encoding="utf-8")


def healthy(now: float | None = None) -> bool:
    """Vrai si le planificateur a tourné récemment (healthcheck du conteneur news)."""
    try:
        age = (now if now is not None else time.time()) - HEARTBEAT.stat().st_mtime
    except OSError:
        return False
    return age < HEARTBEAT_MAX_AGE


def _run_once() -> None:
    from app.db import _sessionmaker

    from app.resumes import resumer_depuis_env

    resumer = resumer_depuis_env()
    limit = int(os.environ.get("NEWS_SUMMARY_MAX", "80"))
    with _sessionmaker()() as session:
        report = fetch_all(session, resumes=SummaryBudget(resumer, limit) if resumer else None)
    log.info("actualités collectées", extra={"fields": {"ajouts": sum(report.values()), "sources": len(report)}})


def main() -> None:
    from app.config import get_settings
    from app.observability import setup_logging

    setup_logging(get_settings().log_format)
    parser = argparse.ArgumentParser(prog="python -m app.news", description="Actualités DevOps et DevSecOps")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("fetch", help="collecter maintenant")
    sub.add_parser("health", help="code 0 si le planificateur a tourné depuis moins de 26 h")
    schedule = sub.add_parser("schedule", help="collecter chaque jour à heure fixe")
    schedule.add_argument("--at", default="06:00", help="heure locale HH:MM (défaut 06:00)")
    schedule.add_argument("--tz", default="Europe/Paris")
    args = parser.parse_args()

    if args.command == "health":
        raise SystemExit(0 if healthy() else 1)
    if args.command == "fetch":
        _run_once()
        return
    tz = ZoneInfo(args.tz)
    try:
        _run_once()  # au démarrage : la page n'est jamais vide
    except Exception:  # pas de réseau au démarrage : on réessaiera à l'heure prévue
        log.exception("collecte en échec")
    while True:
        beat()
        target = next_run(datetime.now(UTC), args.at, tz)
        log.info("prochaine collecte", extra={"fields": {"a": target.isoformat()}})
        time.sleep(max(1.0, (target - datetime.now(UTC)).total_seconds()))
        try:
            _run_once()
        except Exception:  # une panne réseau ne doit pas arrêter le planificateur
            log.exception("collecte en échec")


if __name__ == "__main__":
    main()
