"""Ce que partagent les outils du modèle de fraude : les colonnes, le nom du modèle, le registre."""

from __future__ import annotations

import mlflow
import mlflow.sklearn
import pandas as pd
from mlflow.exceptions import MlflowException

NOM_MODELE = "detection-fraude"
CIBLE = "fraude"
NUMERIQUES = ["heure", "montant_fcfa", "anciennete_compte_jours", "transactions_24h", "ratio_montant_habituel"]
CATEGORIELLES = ["type_transaction", "canal", "ville", "nouveau_beneficiaire"]
ENTREES = NUMERIQUES + CATEGORIELLES


def version_alias(alias: str) -> str | None:
    """La version que pointe un alias du registre, ou None s'il n'existe pas encore."""
    try:
        return mlflow.MlflowClient().get_model_version_by_alias(NOM_MODELE, alias).version
    except MlflowException:
        return None


def charger(version: str):
    return mlflow.sklearn.load_model(f"models:/{NOM_MODELE}/{version}")


def scores(modele, donnees: pd.DataFrame) -> pd.Series:
    """La probabilité de fraude de chaque transaction."""
    return pd.Series(modele.predict_proba(donnees[ENTREES])[:, 1], index=donnees.index)
