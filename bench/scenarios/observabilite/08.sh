#!/usr/bin/env bash
# Chapitre 8 : les liens log → trace et trace → logs dans Grafana, puis une enquête sur une vraie erreur
source "$(dirname "$0")/lib.sh"
attendre_valeur loki 'sum(count_over_time({service="memo"} | json | trace_id != "" [1h]))' 180

# Les deux sources, complétées : on remplace leur bloc des chapitres 4 et 7
step=08-correler/steps/02-liens.md
sources=grafana/provisioning/datasources/sources.yml
block $step yaml 0 | remplacer $sources "$(block 04-logs-loki/steps/01-loki-alloy.md yaml 0)"
block $step yaml 1 | remplacer $sources "$(block 07-traces/steps/01-tempo.md yaml 3)"
docker compose restart grafana
attendre http://127.0.0.1:3000/api/health ok 120

mkdir -p rapports
curl -s -X POST -d '{"taux_erreur": 0.5}' http://127.0.0.1:8080/chaos > /dev/null
./charge.sh 40
curl -s -X POST -d '{}' http://127.0.0.1:8080/chaos > /dev/null
requete='{service="memo"} | json | code >= 500 | trace_id != ""'
attendre_valeur loki "sum(count_over_time($requete [1h]))" 180
id=$(curl -sG http://127.0.0.1:3100/loki/api/v1/query_range --data-urlencode "query=$requete" --data-urlencode 'limit=1' \
  | python3 -c "import json,sys; r=json.load(sys.stdin)['data']['result']; print(json.loads(r[0]['values'][0][1])['trace_id'])")
attendre "http://127.0.0.1:3200/api/v2/traces/$id" STATUS_CODE_ERROR 120   # la trace arrive peu après le log
cat > rapports/enquete.txt <<RAPPORT
Symptôme : 50 % d'erreurs 500 sur /notes pendant la panne (tableau de bord memo).
Trace d'une requête en erreur : $id
Cause : le span « chaos » précède la réponse 500 ; aucune lecture ni écriture des notes.
RAPPORT
