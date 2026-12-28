"""Le blog : la liste, les filtres, un article, la recherche, et les refus de la validation."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.config import get_settings
from app.content.loader import ContentError, load_blog, load_catalog

ERREUR = """---
title: "Une erreur"
date: 2026-12-01
type: erreur
resume: "Un résumé court."
cours: docker-dca
chapitre: 30-nettoyage-images-volumes
auteur: Quelqu'un
symptome: "Error: no space left on device"
---

## Le symptôme
Le message.

## La cause
La raison.

## La solution
La commande.

## Pour éviter que ça revienne
La bonne pratique.
"""


@pytest.fixture(scope="module")
def catalog():
    return load_catalog(get_settings().courses_dir)


def _blog(tmp_path: Path, nom: str, contenu: str) -> Path:
    (tmp_path / "blog").mkdir(exist_ok=True)
    (tmp_path / "blog" / nom).write_text(contenu, encoding="utf-8")
    return tmp_path


def test_les_vrais_articles_sont_valides(catalog) -> None:
    articles = load_blog(get_settings().courses_dir, catalog)
    assert len(articles) >= 6
    assert [a.date for a in articles] == sorted((a.date for a in articles), reverse=True)


def test_un_article_erreur_valide(tmp_path: Path, catalog) -> None:
    [article] = load_blog(_blog(tmp_path, "une-erreur.md", ERREUR), catalog)
    assert article.slug == "une-erreur" and article.minutes >= 1


@pytest.mark.parametrize(
    ("nom", "contenu", "message"),
    [
        ("sans-symptome.md", ERREUR.replace('symptome: "Error: no space left on device"\n', ""), "symptome"),
        ("sans-cause.md", ERREUR.replace("## La cause\n", "## Autre chose\n"), "sections manquantes : La cause"),
        ("desordre.md", ERREUR.replace("## La cause", "## X").replace("## La solution", "## La cause").replace("## X", "## La solution"), "dans cet ordre"),
        ("cours-inconnu.md", ERREUR.replace("cours: docker-dca", "cours: inconnu"), "cours inconnu"),
        ("chapitre-inconnu.md", ERREUR.replace("30-nettoyage-images-volumes", "99-nulle-part"), "chapitre inconnu"),
        ("Majuscules.md", ERREUR, "nom de fichier"),
    ],
)
def test_la_validation_refuse(tmp_path: Path, catalog, nom: str, contenu: str, message: str) -> None:
    with pytest.raises(ContentError, match=message):
        load_blog(_blog(tmp_path, nom, contenu), catalog)


def test_un_conseil_na_pas_besoin_des_sections(tmp_path: Path, catalog) -> None:
    conseil = ERREUR.replace("type: erreur", "type: conseil").replace("## La cause", "## Pourquoi")
    [article] = load_blog(_blog(tmp_path, "un-conseil.md", conseil), catalog)
    assert article.type == "conseil"


def test_la_liste_et_ses_filtres(client: TestClient) -> None:
    tout = client.get("/api/blog").json()
    assert len(tout["articles"]) >= 6
    assert {c["id"] for c in tout["cours"]} >= {"vault", "reseau", "gitlab-ci"}
    premier = tout["articles"][0]
    assert {"slug", "title", "date", "type", "icon", "cours_title", "minutes"} <= set(premier)

    conseils = client.get("/api/blog", params={"type": "conseil"}).json()["articles"]
    assert conseils and all(a["type"] == "conseil" for a in conseils)
    vault = client.get("/api/blog", params={"cours": "vault"}).json()["articles"]
    assert vault and all(a["cours"] == "vault" for a in vault)
    # La recherche ignore les accents et la casse, et cherche aussi dans le message d'erreur
    assert [a["slug"] for a in client.get("/api/blog", params={"q": "NO SUCH HOST"}).json()["articles"]] == [
        "gitlab-runner-artefacts-no-such-host"
    ]
    assert client.get("/api/blog", params={"type": "autre"}).status_code == 422


def test_un_article(client: TestClient) -> None:
    article = client.get("/api/blog/nginx-504-conteneur-recree").json()
    assert article["type"] == "erreur"
    assert article["chapitre"] == "04-http" and article["chapitre_title"]
    assert "upstream timed out" in article["symptome"]
    assert "## La solution" in article["body"]
    assert all(a["cours"] == article["cours"] and a["slug"] != article["slug"] for a in article["autres"])
    assert client.get("/api/blog/inconnu").status_code == 404


def test_la_recherche_globale_trouve_les_articles(client: TestClient) -> None:
    hits = client.get("/api/search", params={"q": "capabilities-self"}).json()
    assert any(h["kind"] == "article" and h["chapter_id"] == "vault-capabilities-self-permission-denied" for h in hits)
