## La démarche

Des tests qui échouent quand il le faut (vérifiés avec des données cassées exprès), puis une barrière qui juge chaque candidat face au champion, sur les mêmes données, globalement et par canal. Enfin la CI, qui fait tout cela sans qu'on y pense.

## Les tests

`pytest.ini` :

```ini
[pytest]
testpaths = tests
pythonpath = entrainement
addopts = -p no:cacheprovider
```

`tests/test_donnees.py` :

```python
"""Les données d'entraînement ont la forme attendue : sinon, on n'entraîne pas."""
import os

import pandas as pd
import pytest

from commun import CIBLE, ENTREES

CHEMIN = os.environ.get("SIKA_DONNEES", "donnees/transactions.csv")


@pytest.fixture(scope="module")
def donnees():
    return pd.read_csv(CHEMIN)


def test_colonnes(donnees):
    assert set(ENTREES + [CIBLE, "id_transaction"]) <= set(donnees.columns)


def test_aucune_valeur_manquante_ni_doublon(donnees):
    assert not donnees.isna().any().any()
    assert donnees["id_transaction"].is_unique


def test_plages(donnees):
    assert donnees["heure"].between(0, 23).all()
    assert donnees["montant_fcfa"].between(1, 2_000_000).all()
    assert (donnees["ratio_montant_habituel"] > 0).all()
    assert set(donnees["canal"]) <= {"ussd", "application"}
    assert set(donnees["nouveau_beneficiaire"]) <= {"Oui", "Non"}


def test_taux_de_fraude(donnees):
    assert set(donnees[CIBLE]) <= {0, 1}
    assert 0.002 < donnees[CIBLE].mean() < 0.10, "taux de fraude invraisemblable : étiquetage cassé ?"
```

`tests/test_modele.py` :

```python
"""Le code d'entraînement produit un modèle utile, et qui réagit dans le bon sens."""
import os

import pandas as pd
import pytest
from sklearn.metrics import average_precision_score

from choisir_seuil import cout
from commun import CIBLE, ENTREES
from entrainer import construire

CHEMIN = os.environ.get("SIKA_DONNEES", "donnees/transactions.csv")


@pytest.fixture(scope="module")
def evaluation():
    return pd.read_csv("donnees/evaluation.csv")


@pytest.fixture(scope="module")
def modele():
    donnees = pd.read_csv(CHEMIN)
    return construire("logistique", 42).fit(donnees[ENTREES], donnees[CIBLE])


def test_pr_auc_minimale(modele, evaluation):
    # Au hasard, la PR-AUC vaut le taux de fraude (environ 0,015) : on exige bien plus
    assert average_precision_score(evaluation[CIBLE], modele.predict_proba(evaluation[ENTREES])[:, 1]) >= 0.40


def test_montant_inhabituel_plus_suspect(modele, evaluation):
    normales = evaluation.head(200).copy()
    inhabituelles = normales.assign(ratio_montant_habituel=normales["ratio_montant_habituel"] * 5)
    assert (modele.predict_proba(inhabituelles[ENTREES])[:, 1].mean()
            > modele.predict_proba(normales[ENTREES])[:, 1].mean())


def test_cout_des_erreurs():
    donnees = pd.DataFrame({"fraude": [1, 0, 0], "montant_fcfa": [50_000, 10_000, 10_000]})
    scores = pd.Series([0.2, 0.9, 0.1])
    assert cout(donnees, scores, 0.5, 1500) == 50_000 + 1500     # la fraude passe, un client honnête bloqué
    assert cout(donnees, scores, 0.1, 1500) == 2 * 1500          # la fraude bloquée, deux honnêtes bloqués
```

```bash
docker compose run --rm -T --no-deps outils pytest -q
# 7 passed
# Vérifier que les tests savent échouer
awk -F, 'BEGIN { OFS = "," } NR == 1 { print; next } { $NF = 0; print }' donnees/transactions.csv > donnees/.casse.csv
docker compose run --rm -T --no-deps -e SIKA_DONNEES=donnees/.casse.csv outils pytest -q   # échoue : taux de fraude
rm donnees/.casse.csv
```

## La barrière

`entrainement/promouvoir.py` :

```python
#!/usr/bin/env python3
"""La barrière : promeut une version au rang de champion, seulement si elle fait au moins aussi bien.

    python entrainement/promouvoir.py 3 --evaluation donnees/evaluation.csv
    python entrainement/promouvoir.py 3 --evaluation donnees/evaluation.csv --essai

Le candidat et le champion sont évalués sur les MÊMES données : PR-AUC globale, et
par canal (ussd, application). Refusé (code 1) si le candidat est sous le seuil, fait
moins bien que le champion, ou laisse tomber un canal. L'ancien champion devient
« precedent » : c'est le retour arrière. --essai : juger sans rien promouvoir.
"""

from __future__ import annotations

import argparse
import sys

import mlflow
import pandas as pd
from sklearn.metrics import average_precision_score

from commun import CIBLE, NOM_MODELE, charger, scores, version_alias

SEGMENT = "canal"


def evaluer(version: str, donnees: pd.DataFrame) -> tuple[float, dict[str, float]]:
    s = scores(charger(version), donnees)
    par_canal = {c: float(average_precision_score(g[CIBLE], s[g.index])) for c, g in donnees.groupby(SEGMENT)}
    return float(average_precision_score(donnees[CIBLE], s)), par_canal


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("version", help="la version candidate")
    parser.add_argument("--evaluation", default="donnees/evaluation.csv")
    parser.add_argument("--seuil", type=float, default=0.25, help="PR-AUC minimale")
    parser.add_argument("--tolerance", type=float, default=0.005, help="recul toléré face au champion")
    parser.add_argument("--essai", action="store_true", help="juger sans rien promouvoir (une pull request)")
    args = parser.parse_args()

    donnees = pd.read_csv(args.evaluation)
    champion = version_alias("champion")
    if champion == args.version:
        print(f"la version {args.version} est déjà le champion")
        return 0
    candidat, canaux = evaluer(args.version, donnees)
    pr_champion, canaux_champion = evaluer(champion, donnees) if champion else (None, {})
    print(f"candidat v{args.version} : PR-AUC {candidat:.4f}"
          + (f" | champion v{champion} : PR-AUC {pr_champion:.4f}" if champion else " | pas encore de champion"))
    for c, v in sorted(canaux.items()):
        print(f"  {c:12} {v:.4f}" + (f"  (champion {canaux_champion[c]:.4f})" if c in canaux_champion else ""))

    motifs = []
    if candidat < args.seuil:
        motifs.append(f"PR-AUC sous le seuil de {args.seuil}")
    if pr_champion is not None and candidat < pr_champion - args.tolerance:
        motifs.append("moins bon que le champion")
    motifs += [f"canal {c} : recule de {canaux_champion[c] - v:.3f}" for c, v in canaux.items()
               if c in canaux_champion and canaux_champion[c] - v > 0.03]
    if motifs:
        print("refusé : " + " ; ".join(motifs), file=sys.stderr)
        return 1
    if args.essai:
        print(f"accepté : la version {args.version} serait promue (essai, aucun alias modifié)")
        return 0

    client = mlflow.MlflowClient()
    client.set_model_version_tag(NOM_MODELE, args.version, "pr_auc_evaluation", f"{candidat:.4f}")
    if champion:
        client.set_registered_model_alias(NOM_MODELE, "precedent", champion)
    client.set_registered_model_alias(NOM_MODELE, "champion", args.version)
    print(f"promu : la version {args.version} est le nouveau champion"
          + (f" (precedent : v{champion})" if champion else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

```bash
outil python entrainement/entrainer.py --algo hasard       # version 4, pr_auc_validation 0.015
outil python entrainement/promouvoir.py 4
# candidat v4 : PR-AUC 0.0149 | champion v1 : PR-AUC 0.6505
# refusé : PR-AUC sous le seuil de 0.25 ; moins bon que le champion ; canal application : recule de 0.668 ; …
outil python entrainement/promouvoir.py 2
# candidat v2 : PR-AUC 0.6110 | champion v1 : PR-AUC 0.6505
# refusé : moins bon que le champion ; canal application : recule de 0.077
outil python entrainement/promouvoir.py 1
# la version 1 est déjà le champion
```

## Le workflow

`.github/workflows/modele.yml` :

```yaml
# .github/workflows/modele.yml : à chaque modification des données, du code ou des tests
name: Modèle de fraude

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
      - run: docker build -t sika-outils entrainement
      - run: docker run --rm -v "$PWD:/travail" sika-outils pytest -q

  promouvoir:
    # Seulement sur main, et seulement si les tests passent
    needs: tester
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    env:
      MLFLOW_TRACKING_URI: ${{ secrets.MLFLOW_TRACKING_URI }}
    steps:
      - uses: actions/checkout@v6
      - run: docker build -t sika-outils entrainement
      - name: Entraîner, promouvoir si c'est au moins aussi bien, puis recalculer le seuil
        run: |
          outil() { docker run --rm -e MLFLOW_TRACKING_URI -v "$PWD:/travail" sika-outils "$@"; }
          version=$(outil python entrainement/entrainer.py | sed -n 's/^modèle detection-fraude version \([0-9][0-9]*\)$/\1/p')
          outil python entrainement/promouvoir.py "$version" --evaluation donnees/evaluation.csv
          outil python entrainement/choisir_seuil.py --evaluation donnees/evaluation.csv
```

## Les erreurs fréquentes

- **Des tests qui ne peuvent pas échouer.** Tant qu'on ne les a pas vus rouges sur des données cassées, on ne sait pas s'ils protègent.
- **Comparer les PR-AUC de validation.** Deux modèles validés sur des données différentes ne se comparent pas : la barrière réévalue les deux sur le même fichier.
- **Pas de plancher.** Sans champion (le tout premier modèle), seule une PR-AUC minimale empêche de promouvoir le hasard.
- **Juger seulement la moyenne.** Un modèle peut progresser globalement et reculer sur l'USSD, c'est-à-dire pour les clients sans smartphone.
- **Oublier le seuil dans la CI.** Un nouveau champion avec l'ancien seuil bloque trop, ou pas assez.
