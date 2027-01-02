#!/usr/bin/env python3
"""Entraîne le modèle de détection de fraude de Sika, et l'enregistre dans MLflow.

    python entrainement/entrainer.py --donnees donnees/transactions.csv --algo boosting --graine 42
    python entrainement/entrainer.py --donnees donnees/transactions.csv donnees/campagne_etiquetee.csv

Plusieurs fichiers de données sont concaténés. Enregistre la course dans l'expérience
« detection-fraude » (paramètres, PR-AUC de validation, empreinte des données) et le
modèle dans le registre, sans le promouvoir : c'est le rôle de promouvoir.py.
"""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

import mlflow
import mlflow.sklearn
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from commun import CATEGORIELLES, CIBLE, ENTREES, NOM_MODELE, NUMERIQUES


def empreinte(fichiers: list[Path]) -> str:
    """SHA-256 des données, dans l'ordre : les mêmes octets donnent la même empreinte."""
    h = hashlib.sha256()
    for f in fichiers:
        h.update(f.read_bytes())
    return h.hexdigest()


def construire(algo: str, graine: int) -> Pipeline:
    preparation = ColumnTransformer([
        ("numeriques", StandardScaler(), NUMERIQUES),
        ("categorielles", OneHotEncoder(handle_unknown="ignore"), CATEGORIELLES),
    ])
    modeles = {
        "logistique": LogisticRegression(max_iter=1000),
        "boosting": GradientBoostingClassifier(n_estimators=200, max_depth=3, learning_rate=0.1, random_state=graine),
        "hasard": DummyClassifier(strategy="stratified", random_state=graine),   # pour tester la barrière
    }
    return Pipeline([("preparation", preparation), ("modele", modeles[algo])])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--donnees", type=Path, nargs="+", default=[Path("donnees/transactions.csv")])
    parser.add_argument("--algo", choices=["logistique", "boosting", "hasard"], default="boosting")
    parser.add_argument("--graine", type=int, default=42)
    args = parser.parse_args()

    donnees = pd.concat([pd.read_csv(f) for f in args.donnees], ignore_index=True)
    X_train, X_val, y_train, y_val = train_test_split(
        donnees[ENTREES], donnees[CIBLE], test_size=0.2, stratify=donnees[CIBLE], random_state=args.graine)
    pipeline = construire(args.algo, args.graine).fit(X_train, y_train)
    # 1,5 % de fraudes : l'exactitude ne veut rien dire (99 % en ne bloquant rien). La PR-AUC, si.
    pr_auc = round(float(average_precision_score(y_val, pipeline.predict_proba(X_val)[:, 1])), 4)

    mlflow.set_experiment(NOM_MODELE)
    with mlflow.start_run(run_name=f"{args.algo}-{args.graine}"):
        mlflow.log_params({"algo": args.algo, "graine": args.graine,
                           "donnees": ",".join(str(f) for f in args.donnees), "lignes": len(donnees)})
        mlflow.log_metric("pr_auc_validation", pr_auc)
        mlflow.set_tag("donnees_sha256", empreinte(args.donnees))
        info = mlflow.sklearn.log_model(
            pipeline, name="modele", registered_model_name=NOM_MODELE, input_example=X_train.head(3),
            skops_trusted_types=["sklearn.tree._tree.Tree"])
    print(f"pr_auc_validation {pr_auc}")
    print(f"modèle {NOM_MODELE} version {info.registered_model_version}")


if __name__ == "__main__":
    main()
