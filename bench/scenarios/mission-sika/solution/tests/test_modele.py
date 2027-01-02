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
