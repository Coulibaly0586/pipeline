---
title: Tester les données et le modèle
points: 50
checks:
  - name: "Les tests passent"
    run: |-
      docker compose run --rm -T --no-deps entrainement pytest -q 2>&1 | tail -n 1
    expect:
      matches: '^[0-9]+ passed'
  - name: "Au moins 8 tests : données, entraînement, comportement"
    run: |-
      docker compose run --rm -T --no-deps entrainement pytest --collect-only -q 2> /dev/null | grep -c '::'
    expect:
      gt: 7
  - name: "Ton test à toi : plus d'historique de remboursement, moins de risque"
    run: |-
      docker compose run --rm -T --no-deps entrainement pytest -q -k anterieurs 2>&1 | tail -n 1
    expect:
      matches: '^[1-9][0-9]* passed, [0-9]+ deselected'
  - name: "Les tests refusent des données corrompues (un emprunteur de -5 ans)"
    run: |-
      sed '2s/^\([^,]*\),[0-9]*,/\1,-5,/' donnees/prets.csv > donnees/.corrompu.csv; docker compose run --rm -T --no-deps -e KORI_DONNEES=donnees/.corrompu.csv entrainement pytest -q tests/test_donnees.py > /dev/null 2>&1; code=$?; rm -f donnees/.corrompu.csv; [ "$code" -ne 0 ] && echo "données refusées" || echo "les tests acceptent un âge négatif"
    expect:
      equals: "données refusées"
hints:
  - "« ModuleNotFoundError: entrainer » : pytest.ini doit dire pythonpath = entrainement, et se trouver dans ~/kori."
  - "Les tests lisent KORI_DONNEES (donnees/prets.csv par défaut) : c'est ce qui permet de tester un autre fichier."
  - "--no-deps : les tests n'ont pas besoin de MLflow, inutile d'attendre qu'il démarre."
  - "Ton test doit avoir « anterieurs » dans son nom (pytest -k anterieurs le sélectionne) : inspire-toi de test_plus_de_revenu_moins_de_risque."
---

Dans `~/kori`, `pytest.ini` dit à pytest où sont les tests, et où trouver `entrainer.py` :

```ini
[pytest]
testpaths = tests
pythonpath = entrainement
addopts = -p no:cacheprovider
```

`tests/test_donnees.py` : les données ont la forme attendue, sinon on n'entraîne pas.

```python
"""Les données d'entraînement ont la forme attendue : sinon, on n'entraîne pas."""
import os

import pandas as pd
import pytest

CHEMIN = os.environ.get("KORI_DONNEES", "donnees/prets.csv")
COLONNES = ["id_pret", "age", "ville", "secteur_activite", "revenu_mensuel_fcfa", "montant_pret_fcfa",
            "duree_mois", "prets_anterieurs", "groupe_solidaire", "defaut"]
SECTEURS = {"Commerce", "Agriculture", "Artisanat", "Transport", "Restauration", "Élevage"}


@pytest.fixture(scope="module")
def donnees():
    return pd.read_csv(CHEMIN)


def test_colonnes(donnees):
    assert list(donnees.columns) == COLONNES


def test_aucune_valeur_manquante(donnees):
    assert not donnees.isna().any().any()


def test_aucun_doublon(donnees):
    assert donnees["id_pret"].is_unique


def test_plages(donnees):
    assert donnees["age"].between(18, 75).all()
    assert (donnees["revenu_mensuel_fcfa"] > 0).all()
    assert (donnees["montant_pret_fcfa"] > 0).all()
    assert donnees["duree_mois"].between(1, 60).all()
    assert (donnees["prets_anterieurs"] >= 0).all()


def test_categories(donnees):
    assert set(donnees["secteur_activite"]) <= SECTEURS
    assert set(donnees["groupe_solidaire"]) <= {"Oui", "Non"}


def test_cible(donnees):
    assert set(donnees["defaut"]) <= {0, 1}
    assert 0.05 < donnees["defaut"].mean() < 0.5, "taux de défaut invraisemblable"
```

`tests/test_modele.py` : le code d'entraînement produit un modèle utile, stable, et qui a du bon sens.

```python
"""Le code d'entraînement produit un modèle utile, stable et cohérent."""
import os

import pandas as pd
import pytest
from sklearn.metrics import roc_auc_score

from entrainer import CATEGORIELLES, CIBLE, NUMERIQUES, construire

CHEMIN = os.environ.get("KORI_DONNEES", "donnees/prets.csv")


@pytest.fixture(scope="module")
def jeux():
    donnees = pd.read_csv(CHEMIN)
    evaluation = pd.read_csv("donnees/evaluation.csv")
    return donnees[NUMERIQUES + CATEGORIELLES], donnees[CIBLE], evaluation


@pytest.fixture(scope="module")
def modele(jeux):
    X, y, _ = jeux
    return construire("boosting", 42).fit(X, y)


def test_auc_minimale(modele, jeux):
    _, _, evaluation = jeux
    assert roc_auc_score(evaluation[CIBLE], modele.predict_proba(evaluation)[:, 1]) >= 0.75


def test_bat_le_hasard(modele, jeux):
    X, y, evaluation = jeux
    hasard = construire("hasard", 42).fit(X, y)
    auc = lambda m: roc_auc_score(evaluation[CIBLE], m.predict_proba(evaluation)[:, 1])
    assert auc(modele) > auc(hasard) + 0.2


def test_reproductible(jeux):
    X, y, evaluation = jeux
    a = construire("boosting", 42).fit(X, y).predict_proba(evaluation)
    b = construire("boosting", 42).fit(X, y).predict_proba(evaluation)
    assert (a == b).all()


def test_plus_de_revenu_moins_de_risque(modele, jeux):
    _, _, evaluation = jeux
    client = evaluation.head(50).copy()
    riche = client.assign(revenu_mensuel_fcfa=client["revenu_mensuel_fcfa"] * 3)
    assert modele.predict_proba(riche)[:, 1].mean() < modele.predict_proba(client)[:, 1].mean()
```

**À toi.** Ajoute à `tests/test_modele.py` un test de comportement écrit par toi : à situation égale, un emprunteur qui a déjà remboursé **trois prêts de plus** doit avoir, en moyenne, un risque plus faible. Son nom doit contenir `anterieurs` (par exemple `test_plus_de_prets_anterieurs_moins_de_risque`). Inspire-toi de `test_plus_de_revenu_moins_de_risque`.

Lance-les dans l'image d'entraînement :

```bash
cd ~/kori
docker compose run --rm --no-deps entrainement pytest -q
```

Corromps maintenant une copie des données, et vérifie que les tests l'arrêtent :

```bash
sed '2s/^\([^,]*\),[0-9]*,/\1,-5,/' donnees/prets.csv > /tmp/corrompu.csv && cp /tmp/corrompu.csv donnees/.corrompu.csv
docker compose run --rm --no-deps -e KORI_DONNEES=donnees/.corrompu.csv entrainement pytest -q tests/test_donnees.py
rm donnees/.corrompu.csv
```

`test_plages` échoue et dit pourquoi : c'est exactement ce qu'on veut voir **avant** d'entraîner un modèle sur un export défectueux.
