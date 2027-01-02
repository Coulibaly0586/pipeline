---
title: La barrière de promotion
points: 60
checks:
  - name: "ci.sh est exécutable, et refuse de tourner sans ses deux arguments"
    run: |-
      [ -x ci.sh ] && { ./ci.sh > /dev/null 2>&1; echo "code $?"; } || echo "ci.sh absent ou non exécutable"
    expect:
      equals: "code 1"
  - name: "Le modèle au hasard a été entraîné et enregistré, et la barrière le refuse"
    run: |-
      v=$(curl -s -G http://127.0.0.1:5010/api/2.0/mlflow/model-versions/search --data-urlencode "filter=name='risque-credit'" | python3 -c "
      import json, sys, urllib.request as u
      for v in json.load(sys.stdin)['model_versions']:
          run = json.load(u.urlopen('http://127.0.0.1:5010/api/2.0/mlflow/runs/get?run_id=' + v['run_id']))['run']
          if {p['key']: p['value'] for p in run['data']['params']}.get('algo') == 'hasard':
              print(v['version']); break"); [ -n "$v" ] || { echo "aucune version entraînée avec --algo hasard"; exit 0; }; docker compose run --rm -T entrainement python entrainement/promouvoir.py "$v" --evaluation donnees/evaluation.csv > /dev/null 2>&1 && echo "v$v acceptée" || echo "v$v refusée"
    expect:
      matches: '^v[0-9]+ refusée$'
  - name: "Le champion n'a jamais été le modèle au hasard"
    run: |-
      r=$(curl -s 'http://127.0.0.1:5010/api/2.0/mlflow/registered-models/alias?name=risque-credit&alias=champion' | python3 -c "import json, sys; print(json.load(sys.stdin)['model_version']['run_id'])"); curl -s "http://127.0.0.1:5010/api/2.0/mlflow/runs/get?run_id=$r" | python3 -c "import json, sys; print({p['key']: p['value'] for p in json.load(sys.stdin)['run']['data']['params']}['algo'])"
    expect:
      matches: '^(boosting|logistique)$'
  - name: "La barrière juge aussi chaque secteur d'activité : l'AUC de chacun est affichée"
    run: |-
      v=$(curl -s -G http://127.0.0.1:5010/api/2.0/mlflow/model-versions/search --data-urlencode "filter=name='risque-credit'" | python3 -c "
      import json, sys, urllib.request as u
      for v in json.load(sys.stdin)['model_versions']:
          run = json.load(u.urlopen('http://127.0.0.1:5010/api/2.0/mlflow/runs/get?run_id=' + v['run_id']))['run']
          if {p['key']: p['value'] for p in run['data']['params']}.get('algo') == 'logistique':
              print(v['version']); break"); docker compose run --rm -T entrainement python entrainement/promouvoir.py "$v" --evaluation donnees/evaluation.csv 2> /dev/null | grep -cE '^ +(Agriculture|Artisanat|Commerce|Restauration|Transport|Élevage) +0\.[0-9]{4}'
    expect:
      gt: 1
  - name: "Le workflow GitHub Actions teste sur chaque modification, et ne promeut qu'après les tests"
    run: |-
      docker run --rm -v "$PWD:/travail" kori-entrainement python -c "
      import yaml
      texte = open('.github/workflows/modele.yml').read()
      jobs = yaml.safe_load(texte)['jobs']
      print('pytest' in str(jobs['tester']), jobs['promouvoir'].get('needs') == 'tester', 'promouvoir.py' in texte, 'secrets.MLFLOW_TRACKING_URI' in texte)"
    expect:
      equals: "True True True True"
hints:
  - "« code 0 » pour ci.sh sans argument : la ligne donnees=${1:?usage ...} arrête le script quand l'argument manque."
  - "« aucune version entraînée avec --algo hasard » : lance ALGO=hasard ./ci.sh donnees/prets.csv donnees/evaluation.csv."
  - "promouvoir.py accepte le modèle au hasard : vérifie le test du seuil (candidat < seuil), avant la comparaison au champion."
  - "Aucune ligne par secteur : evaluer() doit grouper par secteur_activite, et seuls les secteurs d'au moins 100 prêts comptent."
---

Écris `entrainement/promouvoir.py` : il évalue le candidat et le champion **sur les mêmes données**, et ne promeut que si le candidat passe le seuil, bat le champion d'une marge, et ne laisse tomber **aucun secteur d'activité**.

```python
#!/usr/bin/env python3
"""Promeut une version du modèle au rang de champion, seulement si elle est meilleure.

    python promouvoir.py 3 --evaluation donnees/evaluation.csv

Le candidat et le champion sont évalués sur les MÊMES données. Le candidat est
promu s'il atteint le seuil minimal, bat le champion d'au moins la marge, et ne
laisse tomber aucun secteur d'activité (AUC par segment).
L'ancien champion devient « precedent » : c'est le retour arrière.
Code de sortie 1 si le candidat est refusé.
"""

from __future__ import annotations

import argparse
import sys

import mlflow
import mlflow.sklearn
import pandas as pd
from mlflow.exceptions import MlflowException
from sklearn.metrics import roc_auc_score

NOM_MODELE = "risque-credit"
SEGMENT = "secteur_activite"
EFFECTIF_MIN = 100         # en dessous, l'AUC d'un segment varie trop d'un échantillon à l'autre pour juger
AUC_MIN_SEGMENT = 0.70     # aucun secteur ne doit être servi par un modèle presque au hasard
PERTE_MAX_SEGMENT = 0.03   # ni perdre plus que cela par rapport au champion


def evaluer(version: str, donnees: pd.DataFrame) -> tuple[float, dict[str, float]]:
    """L'AUC globale, et l'AUC de chaque secteur assez représenté."""
    modele = mlflow.sklearn.load_model(f"models:/{NOM_MODELE}/{version}")
    proba = pd.Series(modele.predict_proba(donnees)[:, 1], index=donnees.index)
    segments = {s: float(roc_auc_score(g["defaut"], proba[g.index]))
                for s, g in donnees.groupby(SEGMENT) if len(g) >= EFFECTIF_MIN and g["defaut"].nunique() == 2}
    return float(roc_auc_score(donnees["defaut"], proba)), segments


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("version", help="la version candidate")
    parser.add_argument("--evaluation", default="donnees/evaluation.csv")
    parser.add_argument("--seuil", type=float, default=0.75, help="AUC minimale")
    parser.add_argument("--marge", type=float, default=0.01, help="avance minimale sur le champion")
    args = parser.parse_args()

    client = mlflow.MlflowClient()
    donnees = pd.read_csv(args.evaluation)
    try:
        champion = client.get_model_version_by_alias(NOM_MODELE, "champion").version
    except MlflowException:
        champion = None
    if champion == args.version:
        print(f"la version {args.version} est déjà le champion")
        return 0

    candidat, segments = evaluer(args.version, donnees)
    auc_champion, segments_champion = evaluer(champion, donnees) if champion else (None, {})
    print(f"candidat v{args.version} : AUC {candidat:.4f}"
          + (f" | champion v{champion} : AUC {auc_champion:.4f}" if champion else " | pas encore de champion"))
    for s, auc in sorted(segments.items()):
        print(f"  {s:13} {auc:.4f}" + (f"  (champion {segments_champion[s]:.4f})" if s in segments_champion else ""))

    motifs = []
    if candidat < args.seuil:
        motifs.append(f"AUC sous le seuil de {args.seuil}")
    if auc_champion is not None and candidat < auc_champion + args.marge:
        motifs.append(f"ne bat pas le champion d'au moins {args.marge}")
    motifs += [f"{s} : AUC {a:.3f} sous {AUC_MIN_SEGMENT}" for s, a in segments.items() if a < AUC_MIN_SEGMENT]
    motifs += [f"{s} : perd {segments_champion[s] - a:.3f} face au champion" for s, a in segments.items()
               if s in segments_champion and segments_champion[s] - a > PERTE_MAX_SEGMENT]
    if motifs:
        print("refusé : " + " ; ".join(motifs), file=sys.stderr)
        return 1

    client.set_model_version_tag(NOM_MODELE, args.version, "auc_evaluation", f"{candidat:.4f}")
    if champion:
        client.set_registered_model_alias(NOM_MODELE, "precedent", champion)
    client.set_registered_model_alias(NOM_MODELE, "champion", args.version)
    print(f"promu : la version {args.version} est le nouveau champion"
          + (f" (precedent : v{champion})" if champion else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

Écris `ci.sh`, à la racine de `~/kori` : tests, entraînement, promotion. La moindre erreur arrête tout (`set -e`).

```bash
#!/usr/bin/env bash
# ci.sh <donnees.csv> <evaluation.csv> : tester, entraîner, puis promouvoir si c'est mieux.
# ALGO=logistique ./ci.sh ... pour essayer un autre algorithme (boosting par défaut).
set -euo pipefail
donnees=${1:?usage : ./ci.sh <donnees.csv> <evaluation.csv>}
evaluation=${2:?usage : ./ci.sh <donnees.csv> <evaluation.csv>}
outil() { docker compose run --rm -T -e KORI_DONNEES="$donnees" entrainement "$@"; }

echo "== 1/3 tests des données et du modèle"
outil pytest -q

echo "== 2/3 entraînement"
sortie=$(outil python entrainement/entrainer.py --donnees "$donnees" --algo "${ALGO:-boosting}")
echo "$sortie"
version=$(echo "$sortie" | sed -n 's/^modèle risque-credit version \([0-9][0-9]*\)$/\1/p')
[ -n "$version" ] || { echo "aucune version enregistrée dans MLflow" >&2; exit 1; }

echo "== 3/3 promotion de la version $version"
outil python entrainement/promouvoir.py "$version" --evaluation "$evaluation"
```

```bash
cd ~/kori
chmod +x ci.sh
./ci.sh donnees/prets.csv donnees/evaluation.csv
```

Regarde le tableau par secteur : un modèle peut progresser en moyenne et se dégrader pour les agriculteurs. Chez un prêteur, c'est une injustice et un risque, même si l'AUC globale monte. La barrière refuse donc aussi un candidat qui laisse tomber un secteur.

Refusé : le candidat est identique au champion (même code, mêmes données, même graine), il ne le bat pas. Aucun changement en production, et c'est exactement ce qu'on veut.

Essaie maintenant de faire passer un modèle qui tire au sort :

```bash
ALGO=hasard ./ci.sh donnees/prets.csv donnees/evaluation.csv
```

Les tests passent (ils vérifient les données et le code du boosting), le modèle est enregistré dans MLflow… et la barrière le refuse : AUC sous le seuil. Sans elle, un simple `--algo` de travers partait en production.

Enfin, le même enchaînement pour GitHub Actions, dans `.github/workflows/modele.yml` :

```yaml
# .github/workflows/modele.yml : à chaque modification des données, du code ou des tests
name: Modèle de risque

on:
  push:
    paths: ["donnees/**", "entrainement/**", "tests/**"]
  pull_request:
    paths: ["donnees/**", "entrainement/**", "tests/**"]

jobs:
  tester:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v6
      - run: docker build -t kori-entrainement entrainement
      - run: docker run --rm -v "$PWD:/travail" kori-entrainement pytest -q

  promouvoir:
    # Seulement sur main, et seulement si les tests passent
    needs: tester
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    env:
      MLFLOW_TRACKING_URI: ${{ secrets.MLFLOW_TRACKING_URI }}
    steps:
      - uses: actions/checkout@v6
      - run: docker build -t kori-entrainement entrainement
      - name: Entraîner, puis promouvoir si c'est mieux que le champion
        run: |
          outil() { docker run --rm -e MLFLOW_TRACKING_URI -v "$PWD:/travail" kori-entrainement "$@"; }
          version=$(outil python entrainement/entrainer.py | sed -n 's/^modèle risque-credit version \([0-9][0-9]*\)$/\1/p')
          outil python entrainement/promouvoir.py "$version" --evaluation donnees/evaluation.csv
```

```bash
mkdir -p .github/workflows    # puis écris modele.yml dedans
```

> Dans GitHub Actions, le serveur MLflow doit être joignable depuis Internet, protégé par une authentification : son adresse (avec l'identifiant) va dans le secret `MLFLOW_TRACKING_URI`, jamais dans le fichier.
