"""Entraîne le modèle de risque de Kori et l'enregistre dans le registre MLflow du cluster.

    python entrainer.py --donnees donnees/prets.csv
    python entrainer.py --donnees donnees/prets_v2.csv --equilibrer

--equilibrer : les défauts pèsent autant que les remboursements pendant l'entraînement.
Dernière ligne affichée : « modèle risque-credit version N ».
"""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

import mlflow
import mlflow.sklearn
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.utils.class_weight import compute_sample_weight

NUMERIQUES = ["age", "revenu_mensuel_fcfa", "montant_pret_fcfa", "duree_mois", "prets_anterieurs"]
CATEGORIELLES = ["ville", "secteur_activite", "groupe_solidaire"]
NOM_MODELE = "risque-credit"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--donnees", type=Path, default=Path("donnees/prets.csv"))
    parser.add_argument("--graine", type=int, default=42)
    parser.add_argument("--equilibrer", action="store_true")
    args = parser.parse_args()

    donnees = pd.read_csv(args.donnees)
    evaluation = pd.read_csv("donnees/evaluation.csv")
    modele = Pipeline([
        ("preparation", ColumnTransformer([
            ("numeriques", StandardScaler(), NUMERIQUES),
            ("categorielles", OneHotEncoder(handle_unknown="ignore"), CATEGORIELLES)])),
        ("modele", GradientBoostingClassifier(
            n_estimators=150, max_depth=2, learning_rate=0.1, subsample=0.8, random_state=args.graine)),
    ])
    poids = compute_sample_weight("balanced", donnees["defaut"]) if args.equilibrer else None
    modele.fit(donnees[NUMERIQUES + CATEGORIELLES], donnees["defaut"], modele__sample_weight=poids)
    auc = round(float(roc_auc_score(evaluation["defaut"], modele.predict_proba(evaluation)[:, 1])), 4)

    mlflow.set_experiment(NOM_MODELE)
    with mlflow.start_run():
        mlflow.log_params({"donnees": str(args.donnees), "graine": args.graine, "equilibrer": args.equilibrer})
        mlflow.log_metric("auc_evaluation", auc)
        mlflow.set_tag("donnees_sha256", hashlib.sha256(args.donnees.read_bytes()).hexdigest())
        info = mlflow.sklearn.log_model(
            modele, name="modele", registered_model_name=NOM_MODELE, skops_trusted_types=["sklearn.tree._tree.Tree"])
    print(f"AUC sur evaluation.csv : {auc}")
    print(f"modèle {NOM_MODELE} version {info.registered_model_version}")


if __name__ == "__main__":
    main()
