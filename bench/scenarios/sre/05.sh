#!/usr/bin/env bash
# Chapitre 5 : le post-mortem de l'incident du chapitre 4, chiffré, puis ses causes et ses actions
source "$(dirname "$0")/lib.sh"
step=05-postmortem/steps/01-chiffrer.md
run_block $step bash 0
duree=$(python3 -c "
import json
from datetime import datetime
n = [x for x in map(json.loads, open('bipeur/notifications.jsonl')) if x['alerte'] == 'MemoErreurs' and x['statut'] == 'resolved']
lire = lambda s: datetime.strptime(s[:19], '%Y-%m-%dT%H:%M:%S')
print(round((lire(n[-1]['fin']) - lire(n[-1]['debut'])).total_seconds() / 60))")
erreurs=$(curl -sG http://127.0.0.1:9090/api/v1/query \
  --data-urlencode 'query=round(sum(increase(memo_http_requests_total{job="memo", code=~"5.."}[15m])))' \
  | python3 -c "import json, sys; print(json.load(sys.stdin)['data']['result'][0]['value'][1])")
part=$(python3 -c "print(round($erreurs / 500 * 100))")
# Le modèle du cours, avec les vrais chiffres, et la chronologie du journal de l'incident
block $step markdown 0 | python3 -c "
import re, sys
s = sys.stdin.read()
s = re.sub(r'^Durée : .*$', 'Durée : $duree min', s, flags=re.M)
s = re.sub(r'^Requêtes en erreur : .*$', 'Requêtes en erreur : $erreurs', s, flags=re.M)
s = re.sub(r'^Budget d.erreur consommé : .*$', \"Budget d'erreur consommé : $part %\", s, flags=re.M)
chrono = [l for l in open('incident/journal.md', encoding='utf-8') if re.match(r'^- \d\d:\d\d ', l)]
debut, fin = s.index('## Chronologie'), s.index('## Cause racine')
s = s[:debut] + '## Chronologie\n' + ''.join(chrono) + '\n' + s[fin:]
print(s, end='')" > incident/postmortem.md

step=05-postmortem/steps/02-actions.md
python3 - <<'PY'
p = "incident/postmortem.md"
s = open(p, encoding="utf-8").read()
open(p, "w", encoding="utf-8").write(s[:s.index("## Cause racine")])
PY
block $step markdown 0 >> incident/postmortem.md
