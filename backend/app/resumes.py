"""Résumés en français des articles de la veille, écrits par Claude pendant la collecte du matin.

Désactivé tant qu'aucune clé d'API n'est configurée (ANTHROPIC_API_KEY) : la veille garde alors
l'extrait d'origine de chaque article, comme avant. Chaque article n'est résumé qu'une fois, à
partir du contenu publié dans son flux (aucune page n'est récupérée en plus).
"""

from __future__ import annotations

import logging
import os
from collections.abc import Callable

import anthropic

log = logging.getLogger("pipeline.news")

# Un article = un appel ; NEWS_SUMMARY_MODEL permet de choisir un modèle moins cher (claude-haiku-5-5)
DEFAULT_MODEL = "claude-opus-5-5"
MAX_LENGTH = 600  # la colonne et la carte de la page /veille

SYSTEM = (
    "Tu résumes des actualités techniques (DevOps, DevSecOps, cloud) pour des élèves francophones qui "
    "apprennent le métier. Écris en français, en deux ou trois phrases et 450 caractères au plus : ce qui "
    "est annoncé ou ce qui change, puis pourquoi c'est utile à une équipe DevOps. Garde tels quels les noms "
    "de produits, de commandes et les termes techniques usuels. N'invente rien : si le texte fourni est trop "
    "court, résume seulement ce qu'il dit. Réponds par le résumé seul, sans titre, sans préambule ni liste."
)

Resumer = Callable[[str, str], str | None]


def resumer_depuis_env() -> Resumer | None:
    """Le résumeur configuré, ou None si aucune clé d'API n'est fournie (fonction désactivée)."""
    if not os.environ.get("ANTHROPIC_API_KEY"):
        return None
    client = anthropic.Anthropic(timeout=60.0, max_retries=3)
    model = os.environ.get("NEWS_SUMMARY_MODEL", DEFAULT_MODEL)
    return lambda titre, texte: resumer(client, model, titre, texte)


def resumer(client: anthropic.Anthropic, model: str, titre: str, texte: str) -> str | None:
    """Le résumé en français d'un article, ou None si l'API n'a pas pu le produire."""
    contenu = f"Titre : {titre}\n\nTexte publié dans le flux :\n{texte or '(aucun texte : seulement le titre)'}"
    try:
        response = client.beta.messages.create(
            model=model,
            max_tokens=4000,
            # Résumer est simple : un effort bas suffit et coûte moins
            output_config={"effort": "low"},
            # Si le modèle décline une demande (filtre de sécurité), l'API relance sur un autre modèle
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            system=SYSTEM,
            messages=[{"role": "user", "content": contenu}],
        )
    except anthropic.RateLimitError as exc:
        log.warning("résumé : limite de débit atteinte", extra={"fields": {"erreur": str(exc)[:200]}})
        return None
    except anthropic.APIStatusError as exc:
        log.warning("résumé : erreur de l'API", extra={"fields": {"statut": exc.status_code, "erreur": str(exc)[:200]}})
        return None
    except anthropic.APIConnectionError as exc:
        log.warning("résumé : API injoignable", extra={"fields": {"erreur": str(exc)[:200]}})
        return None

    if response.stop_reason == "refusal":
        return None
    texte_resume = " ".join(block.text for block in response.content if block.type == "text").strip()
    if not texte_resume:
        return None
    if len(texte_resume) > MAX_LENGTH:
        texte_resume = texte_resume[: MAX_LENGTH - 1].rsplit(" ", 1)[0] + "…"
    return texte_resume
