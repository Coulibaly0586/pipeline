#!/usr/bin/env bash
# Jalon 2 : MLflow, l'outillage, trois entraînements (dont un en double), le champion, puis le seuil
source "$(dirname "$0")/lib.sh"
mkdir -p entrainement && cp "$S"/entrainement/{Dockerfile,requirements.txt,commun.py,entrainer.py} entrainement/
cp "$S/compose.yaml" compose.yaml && cp "$S/gitignore" .gitignore
printf 'UID=%s\nGID=%s\n' "$(id -u)" "$(id -g)" > .env
docker compose up -d --wait mlflow
docker compose build -q outils
outil python entrainement/entrainer.py --algo logistique
outil python entrainement/entrainer.py --algo boosting
outil python entrainement/entrainer.py --algo logistique      # la même course : même PR-AUC
poser_alias champion "$(version_de logistique donnees/transactions.csv)"   # la meilleure PR-AUC de validation
commit "Entraînement suivi dans MLflow"
cp "$S/entrainement/choisir_seuil.py" entrainement/
outil python entrainement/choisir_seuil.py
commit "Seuil choisi sur le coût des erreurs"
