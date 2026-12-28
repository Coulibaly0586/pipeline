#!/usr/bin/env bash
# Projet final, étape 3 : le post-mortem de l'exercice, avec la durée mesurée de l'alerte
source "$(dirname "$0")/lib.sh"
P="$(cd "$(dirname "$0")/projet" && pwd)"
duree=$(python3 -c "
import json
from datetime import datetime
n = [x for x in map(json.loads, open('bipeur/notifications.jsonl')) if x['alerte'] == 'StatsErreurs' and x['statut'] == 'resolved']
lire = lambda s: datetime.strptime(s[:19], '%Y-%m-%dT%H:%M:%S')
print(round((lire(n[-1]['fin']) - lire(n[-1]['debut'])).total_seconds() / 60))")
erreurs=$(curl -sG http://127.0.0.1:9090/api/v1/query \
  --data-urlencode 'query=round(sum(increase(memo_http_requests_total{job="stats", code=~"5.."}[15m])))' \
  | python3 -c "import json, sys; print(json.load(sys.stdin)['data']['result'][0]['value'][1])")
sed -e "s/DUREE/$duree/" -e "s/ERREURS/$erreurs/" -e "s/HEURE/$(cat /tmp/debut-exercice)/" "$P/postmortem-stats.md" > incident/postmortem-stats.md
