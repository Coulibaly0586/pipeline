#!/usr/bin/env bash
# Contre-test : une promotion sans barrière, le modèle au hasard devient champion
source "$(dirname "$0")/lib.sh"
cat > entrainement/promouvoir.py <<'PY'
import sys
import mlflow
mlflow.MlflowClient().set_registered_model_alias("risque-credit", "champion", sys.argv[1])
print("promu")
PY
outil python entrainement/promouvoir.py "$(version_de hasard donnees/prets.csv)"
