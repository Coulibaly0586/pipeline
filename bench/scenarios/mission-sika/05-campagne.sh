#!/usr/bin/env bash
# Jalon 5, étape 1 : la barrière réparée, la campagne passe par l'API, la vraie performance mesurée
source "$(dirname "$0")/lib.sh"
cp "$S/entrainement/promouvoir.py" entrainement/         # après le contre-test
cp "$S/entrainement/performance_reelle.py" entrainement/
python3 outils/envoyer_lot.py donnees/lot_campagne.csv
outil python entrainement/performance_reelle.py --issues donnees/issues_lot_jour.csv
if outil python entrainement/performance_reelle.py --issues donnees/issues_lot_campagne.csv; then
  echo "la campagne n'a pas déclenché l'alerte" >&2; exit 1
fi
commit "Mesure de la vraie performance"
