#!/usr/bin/env bash
# Chapitre 2 : le serveur MLflow, deux entraînements suivis, le meilleur devient champion
source "$(dirname "$0")/lib.sh"
E=02-experiences/steps
block $E/01-serveur.md yaml 0 > compose.yaml
docker compose up -d --wait
cp "$S/entrainer.py" entrainement/entrainer.py          # le script du chapitre 1, plus le bloc MLflow
contient entrainement/entrainer.py $E/02-champion.md python 0
outil python entrainement/entrainer.py --algo logistique
outil python entrainement/entrainer.py --algo boosting
poser_alias champion "$(version_de boosting donnees/prets.csv)"   # la meilleure AUC de validation
