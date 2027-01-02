---
title: Un script d'entraînement reproductible
points: 50
checks:
  - name: "Deux entraînements donnent exactement les mêmes métriques"
    run: |-
      docker run --rm -u "$(id -u):$(id -g)" -v "$PWD:/travail" kori-entrainement sh -c 'python entrainement/entrainer.py --sortie /tmp/a > /dev/null && python entrainement/entrainer.py --sortie /tmp/b > /dev/null && cmp -s /tmp/a/metriques.json /tmp/b/metriques.json && echo identiques'
    expect:
      equals: "identiques"
  - name: "modeles/metriques.json donne l'empreinte SHA-256 des données d'entraînement"
    run: |-
      python3 -c "import hashlib, json; m = json.load(open('modeles/metriques.json')); print(m['donnees_sha256'] == hashlib.sha256(open(m['donnees'], 'rb').read()).hexdigest())"
    expect:
      equals: "True"
  - name: "Le modèle fait mieux qu'une AUC de 0,75 en validation"
    run: |-
      python3 -c "import json; print(json.load(open('modeles/metriques.json'))['auc_validation'])"
    expect:
      gt: 0.75
  - name: "Le fichier du modèle est un Pipeline : la préparation des données voyage avec le modèle"
    run: |-
      docker run --rm -v "$PWD:/travail" kori-entrainement python -c "import joblib; print(type(joblib.load('modeles/modele.joblib')).__name__)"
    expect:
      equals: "Pipeline"
hints:
  - "Métriques différentes d'une fois sur l'autre : il manque random_state=graine quelque part (le découpage train_test_split, ou le modèle)."
  - "Le chemin des données est relatif à /travail, le dossier monté : lance le script depuis ~/kori."
  - "« Permission denied » en écrivant modeles/ : l'option -u \"$(id -u):$(id -g)\" fait tourner le conteneur sous ton utilisateur."
---

Écris `entrainement/entrainer.py` : le notebook d'Aïcha, rendu reproductible. Ce qui change :

- une **graine** pour le découpage et pour le modèle ;
- la préparation **dans** un `Pipeline` ;
- les paramètres **en arguments** ;
- l'**empreinte** des données dans les métriques.

```python
#!/usr/bin/env python3
"""Entraîne le modèle de risque de défaut de Kori Microfinance.

    python entrainer.py --donnees donnees/prets.csv --algo boosting --graine 42

Écrit modeles/modele.joblib et modeles/metriques.json.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

NUMERIQUES = ["age", "revenu_mensuel_fcfa", "montant_pret_fcfa", "duree_mois", "prets_anterieurs"]
CATEGORIELLES = ["ville", "secteur_activite", "groupe_solidaire"]
CIBLE = "defaut"
NOM_MODELE = "risque-credit"


def empreinte(chemin: Path) -> str:
    """SHA-256 du fichier : deux entraînements sur les mêmes octets ont la même empreinte."""
    return hashlib.sha256(chemin.read_bytes()).hexdigest()


def construire(algo: str, graine: int) -> Pipeline:
    preparation = ColumnTransformer([
        ("numeriques", StandardScaler(), NUMERIQUES),
        ("categorielles", OneHotEncoder(handle_unknown="ignore"), CATEGORIELLES),
    ])
    modeles = {
        "logistique": LogisticRegression(max_iter=1000),
        "boosting": GradientBoostingClassifier(n_estimators=150, max_depth=2, learning_rate=0.1, random_state=graine),
        "hasard": DummyClassifier(strategy="stratified", random_state=graine),   # un modèle qui tire au sort
    }
    return Pipeline([("preparation", preparation), ("modele", modeles[algo])])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--donnees", type=Path, default=Path("donnees/prets.csv"))
    parser.add_argument("--algo", choices=["logistique", "boosting", "hasard"], default="boosting")
    parser.add_argument("--graine", type=int, default=42)
    parser.add_argument("--sortie", type=Path, default=Path("modeles"))
    args = parser.parse_args()

    donnees = pd.read_csv(args.donnees)
    X, y = donnees[NUMERIQUES + CATEGORIELLES], donnees[CIBLE]
    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=args.graine)

    pipeline = construire(args.algo, args.graine).fit(X_train, y_train)
    auc = roc_auc_score(y_val, pipeline.predict_proba(X_val)[:, 1])

    metriques = {
        "algo": args.algo,
        "graine": args.graine,
        "donnees": str(args.donnees),
        "donnees_sha256": empreinte(args.donnees),
        "lignes_entrainement": len(X_train),
        "auc_validation": round(float(auc), 4),
    }
    args.sortie.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, args.sortie / "modele.joblib")
    (args.sortie / "metriques.json").write_text(json.dumps(metriques, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(metriques))


if __name__ == "__main__":
    main()
```

Lance-le deux fois, et compare :

```bash
cd ~/kori
docker run --rm -u "$(id -u):$(id -g)" -v "$PWD:/travail" kori-entrainement python entrainement/entrainer.py
docker run --rm -u "$(id -u):$(id -g)" -v "$PWD:/travail" kori-entrainement python entrainement/entrainer.py
cat modeles/metriques.json
```

Même AUC au dixième de millième près, même empreinte : ce modèle-là, on peut le reconstruire à tout moment.

> `stratify=y` garde la même proportion de défauts (environ 17 %) dans l'entraînement et dans la validation. Sans lui, la validation pourrait tomber par hasard sur un échantillon plus facile.
