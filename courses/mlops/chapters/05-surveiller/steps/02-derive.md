---
title: Mesurer la dérive des données
points: 50
checks:
  - name: "Un mois ordinaire : aucune dérive (code de sortie 0)"
    run: |-
      docker compose run --rm -T --no-deps entrainement python entrainement/derive.py donnees/prets.csv donnees/lot_normal.csv --rapport /tmp/rapport.json > /dev/null 2>&1; echo "code $?"
    expect:
      equals: "code 0"
  - name: "La saison sèche : dérive détectée sur le revenu (code de sortie 1)"
    run: |-
      docker compose run --rm -T --no-deps entrainement sh -c 'python entrainement/derive.py donnees/prets.csv donnees/lot_saison_seche.csv --rapport /tmp/rapport.json > /dev/null 2>&1; echo "code $?"; python -c "import json; print(json.load(open(\"/tmp/rapport.json\"))[\"derivees\"])"'
    expect:
      matches: "^code 1\n\\[.*'revenu_mensuel_fcfa'.*\\]$"
  - name: "Ton psi_categoriel est juste : PSI du secteur d'activité en saison sèche, 0,18"
    run: |-
      docker compose run --rm -T --no-deps entrainement sh -c 'python entrainement/derive.py donnees/prets.csv donnees/lot_saison_seche.csv --rapport /tmp/rapport.json > /dev/null 2>&1; python -c "import json; p = json.load(open(\"/tmp/rapport.json\"))[\"psi\"]; print(round(p[\"secteur_activite\"], 2), round(p[\"groupe_solidaire\"], 2))"'
    expect:
      equals: "0.18 0.0"
  - name: "rapport_derive.json : la dérive mesurée sur le journal de production (400 dernières demandes)"
    run: |-
      python3 -c "import json; r = json.load(open('rapport_derive.json')); print(r['courant'], r['lignes'], sorted(r['psi']) == sorted(['age', 'ville', 'secteur_activite', 'revenu_mensuel_fcfa', 'montant_pret_fcfa', 'duree_mois', 'prets_anterieurs', 'groupe_solidaire']))"
    expect:
      equals: "journal/predictions.jsonl 400 True"
hints:
  - "Le code de sortie compte : la CI ou une tâche planifiée s'en servent pour alerter. sys.exit(main()) le transmet."
  - "« KeyError: 'entree' » : le journal attendu est celui de l'API (.jsonl), où chaque ligne a un champ entree."
  - "Un PSI infini ou NaN : une classe vide donne ln(0). psi() remplace déjà les parts nulles par un petit nombre (np.clip)."
  - "« NotImplementedError: psi_categoriel » : c'est l'exercice de l'étape, la fonction est à écrire."
---

Écris `entrainement/derive.py` : il compare la référence (les données d'entraînement) et le courant (un lot, ou le journal de l'API), variable par variable.

```python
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
    # À toi : les classes sont les catégories (toutes celles vues d'un côté ou de l'autre).
    # Calcule la part de chaque catégorie dans ref, puis dans cour (0 si absente), et renvoie psi(r, c).
    raise NotImplementedError("psi_categoriel")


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
```

**À toi.** `psi_categoriel` n'est pas écrite : c'est ton exercice. Pour une variable catégorielle, les classes sont les catégories elles-mêmes. Prends toutes celles qui apparaissent d'un côté ou de l'autre, calcule la part de chacune dans la référence et dans le courant (0 si elle est absente), puis passe les deux tableaux à `psi()`. `value_counts(normalize=True)` et `reindex(..., fill_value=0)` font presque tout le travail.

Compare d'abord deux lots, un mois ordinaire puis la saison sèche :

```bash
cd ~/kori
docker compose run --rm --no-deps entrainement python entrainement/derive.py donnees/prets.csv donnees/lot_normal.csv
docker compose run --rm --no-deps entrainement python entrainement/derive.py donnees/prets.csv donnees/lot_saison_seche.csv
```

Puis ce que la production a vraiment reçu : les 400 dernières lignes du journal, celles de la saison sèche envoyées à l'étape précédente.

```bash
docker compose run --rm --no-deps entrainement python entrainement/derive.py donnees/prets.csv journal/predictions.jsonl --dernieres 400
cat rapport_derive.json
```

Le revenu a dérivé : les agriculteurs gagnent moins en saison sèche, et ils sont plus nombreux à demander un prêt. Le modèle n'est pas « cassé », il juge des clients qu'il a peu vus. Faut-il le réentraîner tout de suite ? Pas encore : il faut d'abord savoir si ces prêts seront remboursés. C'est le projet final.

> Dans une vraie exploitation, ce calcul tourne chaque jour (une tâche planifiée, ou un job de CI), et son code de sortie déclenche une alerte.
