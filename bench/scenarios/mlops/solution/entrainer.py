#!/usr/bin/env python3
"""Entraîne le modèle de risque de défaut de Kori Microfinance.

    python entrainer.py --donnees donnees/prets.csv --algo boosting --graine 42

Écrit modeles/modele.joblib et modeles/metriques.json. Si MLFLOW_TRACKING_URI
est défini, enregistre aussi l'entraînement dans MLflow (paramètres, métriques,
empreinte des données) et le modèle dans le registre « risque-credit ».
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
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
        "hasard": DummyClassifier(strategy="stratified", random_state=graine),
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

    if os.environ.get("MLFLOW_TRACKING_URI"):
        import mlflow
        import mlflow.sklearn

        mlflow.set_experiment(NOM_MODELE)
        with mlflow.start_run(run_name=f"{args.algo}-{args.graine}"):
            mlflow.log_params({"algo": args.algo, "graine": args.graine, "donnees": str(args.donnees)})
            mlflow.log_metric("auc_validation", metriques["auc_validation"])
            mlflow.set_tag("donnees_sha256", metriques["donnees_sha256"])
            # skops (et non pickle) : le fichier ne peut pas exécuter de code au chargement. Les arbres
            # sont refusés par défaut ; on les déclare de confiance, puisque c'est nous qui les produisons.
            info = mlflow.sklearn.log_model(
                pipeline, name="modele", registered_model_name=NOM_MODELE, input_example=X_train.head(3),
                skops_trusted_types=["sklearn.tree._tree.Tree"])
        print(f"modèle {NOM_MODELE} version {info.registered_model_version}")


if __name__ == "__main__":
    main()
