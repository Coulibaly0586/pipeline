#!/usr/bin/env bash
# Jalon 3 : l'API, le journal, Prometheus et l'alerte ; une journée ordinaire passe par l'API
source "$(dirname "$0")/lib.sh"
cp -r "$S/api" "$S/observabilite" . && mkdir -p journal
docker compose up -d --build --wait
python3 outils/envoyer_lot.py donnees/lot_jour.csv
commit "Service de scoring et surveillance"
