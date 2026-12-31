#!/usr/bin/env python3
"""Choisit les parcours du banc à rejouer, d'après les fichiers modifiés.

    git diff --name-only origin/main...HEAD | python bench/selection.py

Affiche la liste JSON des cours à rejouer (pour le workflow bench.yml) :

  - courses/<cours>/…, bench/plans/<cours>.yaml, bench/scenarios/<cours>/… : ce cours ;
  - projets/<projet>/… : les cours qui utilisent ce projet (cherché dans leurs consignes
    et leurs scénarios) ;
  - tout autre fichier qui déclenche le banc (le moteur du banc, la CLI, le lab,
    backend/app/checks.py, le workflow) : tous les cours ;
  - le reste (le blog, le glossaire, la doc) : aucun.

Le banc complet tourne quand même chaque semaine et à la demande : une image retirée
d'un registre casse un cours sans qu'aucune ligne du dépôt ne change.
"""

from __future__ import annotations

import ast
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

# Ce qui fait tourner tous les parcours : le moteur commun et ce que chaque vérification utilise
TOUT = ("bench/", "lab/", "cli/", "backend/app/checks.py", ".github/workflows/bench.yml")


def cours_du_banc() -> list[str]:
    """Les parcours connus du banc (WORKDIRS de run.py), lus sans importer le backend."""
    arbre = ast.parse((REPO / "bench" / "run.py").read_text(encoding="utf-8"))
    for noeud in arbre.body:
        if isinstance(noeud, ast.Assign) and any(getattr(c, "id", None) == "WORKDIRS" for c in noeud.targets):
            return sorted(ast.literal_eval(noeud.value))
    raise SystemExit("WORKDIRS introuvable dans bench/run.py")


def utilisateurs_du_projet(projet: str, cours: list[str]) -> set[str]:
    """Les cours dont les consignes ou les scénarios citent projets/<projet>."""
    motif = f"projets/{projet}"
    trouves = set()
    for c in cours:
        dossiers = [REPO / "courses" / c, REPO / "bench" / "scenarios" / c]
        for dossier in dossiers:
            if any(motif in f.read_text(encoding="utf-8", errors="ignore") for f in dossier.rglob("*") if f.is_file()):
                trouves.add(c)
                break
    return trouves


def selection(fichiers: list[str], cours: list[str]) -> list[str]:
    choisis: set[str] = set()
    for f in (f.strip().replace("\\", "/") for f in fichiers):
        if not f:
            continue
        morceaux = f.split("/")
        if morceaux[0] == "courses" and len(morceaux) > 2:
            if morceaux[1] in cours:
                choisis.add(morceaux[1])
            continue  # le blog, le glossaire : aucun parcours
        if f.startswith("bench/plans/") and f.endswith(".yaml"):
            nom = Path(f).stem
            if nom in cours:
                choisis.add(nom)
                continue
        if f.startswith("bench/scenarios/") and len(morceaux) > 3:
            if morceaux[2] in cours:
                choisis.add(morceaux[2])
                continue
        if morceaux[0] == "projets" and len(morceaux) > 2:
            choisis |= utilisateurs_du_projet(morceaux[1], cours)
            continue
        if f.startswith(TOUT):
            return cours
    return sorted(choisis)


if __name__ == "__main__":
    if "--tout" in sys.argv:
        print(json.dumps(cours_du_banc()))
    else:
        print(json.dumps(selection(sys.stdin.read().splitlines(), cours_du_banc())))
