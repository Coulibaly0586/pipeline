#!/usr/bin/env bash
# Chapitre 2 : l'inhibition (une panne, une notification), puis une maintenance sous silence
source "$(dirname "$0")/lib.sh"
step=02-bruit/steps/01-inhibition.md
block $step yaml 0 | ajouter alertmanager/alertmanager.yml
run_block $step bash 0
n=$(compte_notif MemoErreurs firing)
curl -s -X POST -d '{"taux_erreur": 0.3, "latence_ms": 800}' http://127.0.0.1:8080/chaos > /dev/null
./charge.sh 480 > /dev/null 2>&1 &     # du trafic pendant toute la panne
attendre_notif MemoErreurs firing "$n"
attendre_cmd 240 alerte_dans_etat MemoLent suppressed   # MemoLent attend for: 1m
curl -s http://127.0.0.1:9093/api/v2/alerts | python3 -c "
import json, sys
for a in json.load(sys.stdin):
    print(a['labels']['alertname'], a['status']['state'], 'étouffée par', a['status']['inhibitedBy'] or '-')
" | tee inhibition.txt
# Fin de panne dans l'ordre inverse : la lenteur d'abord (sinon MemoErreurs retombe avant MemoLent,
# l'inhibition cesse, et MemoLent sonne), puis les erreurs une fois MemoLent retombée
curl -s -X POST -d '{"taux_erreur": 0.3}' http://127.0.0.1:8080/chaos > /dev/null
attendre_cmd 240 alerte_absente MemoLent
n=$(compte_notif MemoErreurs resolved)
curl -s -X POST -d '{}' http://127.0.0.1:8080/chaos > /dev/null
attendre_notif MemoErreurs resolved "$n" 240

step=02-bruit/steps/02-silence.md
run_block $step bash 0
docker compose stop memo
attendre_cmd 150 alerte_dans_etat MemoInjoignable suppressed
curl -s http://127.0.0.1:9093/api/v2/alerts | python3 -c "
import json, sys
for a in json.load(sys.stdin):
    print(a['labels']['alertname'], a['status']['state'], 'silence', a['status']['silencedBy'] or '-')
" | tee maintenance.txt
docker compose start memo
attendre_cmd 90 curl -sf http://127.0.0.1:8080/sante
run_block $step bash 2
