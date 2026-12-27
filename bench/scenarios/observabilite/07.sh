#!/usr/bin/env bash
# Projet final, partie 3 : le tableau de bord sondes, provisionné depuis un fichier
source "$(dirname "$0")/lib.sh"
P="$(cd "$(dirname "$0")/projet" && pwd)"
cp "$P/sondes.json" grafana/dashboards/sondes.json
set -a; . ./.env; set +a
attendre "http://admin:$GRAFANA_ADMIN_PASSWORD@127.0.0.1:3000/api/dashboards/uid/sondes" '"uid":"sondes"' 120
