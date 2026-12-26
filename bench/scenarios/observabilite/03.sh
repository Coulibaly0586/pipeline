#!/usr/bin/env bash
# Chapitre 3 : Grafana, sa source Prometheus et le tableau de bord, par fichiers
source "$(dirname "$0")/lib.sh"
step=03-grafana/steps/01-grafana.md
run_block $step bash 0
mkdir -p grafana/provisioning/datasources grafana/provisioning/dashboards grafana/dashboards
block $step yaml 0 > grafana/provisioning/datasources/sources.yml
block $step yaml 1 | inserer_avant compose.yaml "volumes:"
block $step yaml 2 | remplacer compose.yaml "$(sed -n '/^volumes:/,$p' compose.yaml)"
docker compose up -d
attendre http://127.0.0.1:3000/api/health '"database"'

step=03-grafana/steps/02-tableau-de-bord.md
block $step yaml 0 > grafana/provisioning/dashboards/fournisseur.yml
block $step json 0 > grafana/dashboards/memo.json
python3 -m json.tool grafana/dashboards/memo.json > /dev/null
docker compose restart grafana
set -a; . ./.env; set +a
attendre "http://admin:$GRAFANA_ADMIN_PASSWORD@127.0.0.1:3000/api/dashboards/uid/memo" '"provisioned":true'
