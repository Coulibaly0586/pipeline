"""Évaluation des vérifications pratiques.

La CLI exécute les commandes sur la machine de l'élève et renvoie leur code
de sortie et leur sortie standard. Le jugement se fait ICI, côté serveur :
les valeurs attendues ne quittent jamais la plateforme.
"""

import re

from app.content.models import Expect


def _number(text: str) -> float | None:
    try:
        return float(text)
    except ValueError:
        return None


def evaluate(expect: Expect, exit_code: int, stdout: str) -> bool:
    """Tous les critères présents doivent être respectés (ET logique)."""
    out = stdout.strip()
    if expect.exit_code is not None and exit_code != expect.exit_code:
        return False
    if expect.equals is not None and out != expect.equals:
        return False
    if expect.contains is not None and expect.contains not in out:
        return False
    if expect.not_contains is not None and expect.not_contains in out:
        return False
    if expect.matches is not None and not re.search(expect.matches, out):
        return False
    if expect.lt is not None or expect.gt is not None:
        value = _number(out)
        if value is None:
            return False
        if expect.lt is not None and not value < expect.lt:
            return False
        if expect.gt is not None and not value > expect.gt:
            return False
    return True
