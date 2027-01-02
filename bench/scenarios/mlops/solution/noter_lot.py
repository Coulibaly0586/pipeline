"""Note un lot de demandes avec le champion du registre : le mode par lots (batch).

    python entrainement/noter_lot.py donnees/lot_normal.csv
    python entrainement/noter_lot.py donnees/lot_normal.csv --seuil 0.5
"""

import argparse
from pathlib import Path

import mlflow
import mlflow.sklearn
import numpy as np
import pandas as pd

NOM_MODELE = "risque-credit"

parser = argparse.ArgumentParser()
parser.add_argument("lot")
parser.add_argument("--seuil", type=float, default=0.35, help="probabilité de défaut à partir de laquelle on refuse")
args = parser.parse_args()

# Le même champion que l'API, par le même alias : en ligne ou par lots, une seule source de vérité
version = mlflow.MlflowClient().get_model_version_by_alias(NOM_MODELE, "champion").version
modele = mlflow.sklearn.load_model(f"models:/{NOM_MODELE}/{version}")

demandes = pd.read_csv(args.lot)
probabilites = modele.predict_proba(demandes.drop(columns=["id_pret"]))[:, 1]
resultat = pd.DataFrame({
    "id_pret": demandes["id_pret"],
    "probabilite_defaut": probabilites.round(4),
    "decision": np.where(probabilites >= args.seuil, "refus", "accord"),
    "version": int(version),
})

sortie = Path("predictions") / f"{Path(args.lot).stem}.csv"
sortie.parent.mkdir(exist_ok=True)
resultat.to_csv(sortie, index=False)
taux = 100 * (resultat["decision"] == "refus").mean()
print(f"{len(resultat)} demandes notées par v{version}, taux de refus {taux:.1f} % -> {sortie}")
