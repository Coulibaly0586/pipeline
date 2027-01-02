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
