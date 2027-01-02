#!/usr/bin/env bash
# retour_arriere.sh : le champion et la version « precedent » échangent leur place, puis l'API recharge.
# Le relancer annule le retour arrière.
set -euo pipefail
M=http://127.0.0.1:5010/api/2.0/mlflow
version_de() {
  curl -sf "$M/registered-models/alias?name=risque-credit&alias=$1" \
    | python3 -c 'import json, sys; print(json.load(sys.stdin)["model_version"]["version"])'
}
pointer() {
  curl -sf -X POST -H 'Content-Type: application/json' \
    -d "{\"name\": \"risque-credit\", \"alias\": \"$1\", \"version\": \"$2\"}" "$M/registered-models/alias" > /dev/null
}
precedent=$(version_de precedent) || { echo "aucune version « precedent » : retour arrière impossible" >&2; exit 1; }
champion=$(version_de champion)
pointer champion "$precedent"
pointer precedent "$champion"
echo "champion : v$champion -> v$precedent"
curl -sf -X POST http://127.0.0.1:8010/recharger
echo
