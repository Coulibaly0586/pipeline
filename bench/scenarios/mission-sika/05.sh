#!/usr/bin/env bash
# Jalon 5, étape 2 : le seuil recalculé sur les transactions récentes, l'API rechargée, la campagne rejouée
source "$(dirname "$0")/lib.sh"
outil python entrainement/choisir_seuil.py --evaluation donnees/evaluation_recente.csv
recharger
python3 outils/envoyer_lot.py donnees/lot_campagne.csv
outil python entrainement/performance_reelle.py --issues donnees/issues_lot_campagne.csv --version "$(champion)"
commit "Nouveau champion, entraîné avec la campagne ; seuil recalculé"
