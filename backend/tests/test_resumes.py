"""Résumés en français de la veille : appel à l'API, refus, erreurs, plafond par collecte."""

from types import SimpleNamespace

import anthropic
import httpx
import pytest
from sqlalchemy import select

from app.news import SOURCES, NewsItem, SummaryBudget, fetch_all
from app.resumes import MAX_LENGTH, resumer, resumer_depuis_env

from tests.test_news import _feeds, clean_news, rss  # noqa: F401 (fixture)


def _client(response=None, error: Exception | None = None):
    calls = []

    def create(**kwargs):
        calls.append(kwargs)
        if error:
            raise error
        return response

    return SimpleNamespace(beta=SimpleNamespace(messages=SimpleNamespace(create=create))), calls


def _reply(text: str, stop: str = "end_turn"):
    return SimpleNamespace(stop_reason=stop, content=[SimpleNamespace(type="thinking", text=""), SimpleNamespace(type="text", text=text)])


def test_resume_en_francais_avec_effort_bas_et_repli_sur_refus():
    client, calls = _client(_reply("  Kubernetes 1.37 sort avec un nouveau planificateur.  "))
    assert resumer(client, "claude-opus-5-5", "Kubernetes 1.37", "Release notes…") == (
        "Kubernetes 1.37 sort avec un nouveau planificateur."
    )
    call = calls[0]
    assert call["model"] == "claude-opus-5-5"
    assert call["output_config"] == {"effort": "low"}
    assert call["betas"] == ["server-side-fallback-2026-07-01"] and call["fallbacks"] == "default"
    assert "Kubernetes 1.37" in call["messages"][0]["content"] and "en français" in call["system"]


def test_refus_ou_reponse_vide_donne_none():
    assert resumer(_client(_reply("", stop="refusal"))[0], "m", "t", "x") is None
    assert resumer(_client(_reply("   "))[0], "m", "t", "x") is None


def test_resume_trop_long_coupe_sur_un_mot():
    resume = resumer(_client(_reply("mot " * 400))[0], "m", "t", "x")
    assert resume is not None and len(resume) <= MAX_LENGTH and resume.endswith("…")


def test_api_injoignable_ne_bloque_pas_la_collecte():
    request = httpx.Request("POST", "https://api.anthropic.com/v1/messages")
    try:
        error = anthropic.APIConnectionError(message="réseau", request=request)
    except TypeError:  # selon la version du SDK, la requête attendue est celle de httpx2
        pytest.skip("APIConnectionError attend une requête httpx2")
    assert resumer(_client(error=error)[0], "m", "t", "x") is None


def test_desactive_sans_cle(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    assert resumer_depuis_env() is None


def test_collecte_resume_les_nouveaux_articles_dans_la_limite(clean_news):  # noqa: F811
    kube = next(s for s in SOURCES if s.id == "kubernetes")
    seen = []

    def fake(title: str, text: str) -> str:
        seen.append((title, text))
        return f"Résumé de {title}"

    feed = rss(("Kubernetes A", "https://k8s.io/a", "1"), ("Kubernetes B", "https://k8s.io/b", "2"))
    with _feeds({kube.url: httpx.Response(200, content=feed)}) as client:
        fetch_all(clean_news, client, resumes=SummaryBudget(fake, limit=1))
    resumes = dict(clean_news.execute(select(NewsItem.url, NewsItem.resume_fr)).all())
    assert resumes == {"https://k8s.io/a": "Résumé de Kubernetes A", "https://k8s.io/b": None}
    assert seen == [("Kubernetes A", "Résumé de Kubernetes A")]  # le texte du flux, nettoyé
