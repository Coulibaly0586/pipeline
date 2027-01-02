#!/usr/bin/env python3
"""Mesure la dérive des données entre l'entraînement et la production (PSI).

    python derive.py donnees/prets.csv journal/predictions.jsonl --dernieres 400

COURANT est un CSV ou le journal de l'API (.jsonl, on y lit le champ « entree »).
Écrit rapport_derive.json ; code de sortie 1 si une variable dépasse le seuil.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

NUMERIQUES = ["age", "revenu_mensuel_fcfa", "montant_pret_fcfa", "duree_mois", "prets_anterieurs"]
CATEGORIELLES = ["ville", "secteur_activite", "groupe_solidaire"]


def lire(chemin: Path, dernieres: int | None) -> pd.DataFrame:
    if chemin.suffix == ".jsonl":
        lignes = [json.loads(l) for l in chemin.read_text(encoding="utf-8").splitlines() if l.strip()]
        donnees = pd.DataFrame([l["entree"] for l in lignes])
    else:
        donnees = pd.read_csv(chemin)
    return donnees.tail(dernieres) if dernieres else donnees


def psi(reference: np.ndarray, courant: np.ndarray) -> float:
    """Population Stability Index : somme de (c - r) * ln(c / r) sur les classes."""
    r = np.clip(reference, 1e-4, None)
    c = np.clip(courant, 1e-4, None)
    return float(np.sum((c - r) * np.log(c / r)))


def psi_numerique(ref: pd.Series, cour: pd.Series) -> float:
    # 10 classes de même effectif dans la référence (déciles)
    bornes = np.unique(np.quantile(ref, np.linspace(0, 1, 11)))
    bornes[0], bornes[-1] = -math.inf, math.inf
    r = np.histogram(ref, bornes)[0] / len(ref)
    c = np.histogram(cour, bornes)[0] / len(cour)
    return psi(r, c)


def psi_categoriel(ref: pd.Series, cour: pd.Series) -> float:
    categories = sorted(set(ref) | set(cour))
    r = ref.value_counts(normalize=True).reindex(categories, fill_value=0).to_numpy()
    c = cour.value_counts(normalize=True).reindex(categories, fill_value=0).to_numpy()
    return psi(r, c)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("reference", type=Path)
    parser.add_argument("courant", type=Path)
    parser.add_argument("--dernieres", type=int, help="seulement les N dernières lignes du courant")
    parser.add_argument("--seuil", type=float, default=0.2)
    parser.add_argument("--rapport", type=Path, default=Path("rapport_derive.json"))
    args = parser.parse_args()

    ref, cour = lire(args.reference, None), lire(args.courant, args.dernieres)
    scores = {v: psi_numerique(ref[v], cour[v]) for v in NUMERIQUES}
    scores |= {v: psi_categoriel(ref[v], cour[v]) for v in CATEGORIELLES}
    derivees = sorted(v for v, s in scores.items() if s > args.seuil)

    rapport = {"reference": str(args.reference), "courant": str(args.courant), "lignes": len(cour),
               "seuil": args.seuil, "psi": {v: round(s, 3) for v, s in scores.items()}, "derivees": derivees}
    args.rapport.write_text(json.dumps(rapport, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for v, s in sorted(scores.items(), key=lambda x: -x[1]):
        print(f"{v:22} {s:6.3f}  {'DÉRIVE' if s > args.seuil else 'ok'}")
    if derivees:
        print(f"dérive détectée : {', '.join(derivees)}", file=sys.stderr)
        return 1
    print("pas de dérive")
    return 0


if __name__ == "__main__":
    sys.exit(main())
