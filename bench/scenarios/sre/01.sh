#!/usr/bin/env bash
# Chapitre 1 : la pile, ses règles, puis le routage ; un avertissement en ticket, un critique à l'astreinte
source "$(dirname "$0")/lib.sh"
step=01-astreinte/steps/01-pile.md
mkdir -p app prometheus alertmanager bipeur && cp -r "$BENCH_REPO/projets/obs-memo/." app/   # la consigne le récupère depuis main
block $step python 0 > bipeur/bipeur.py
block $step yaml 0 > prometheus/prometheus.yml
block $step yaml 1 > prometheus/alertes.yml
block $step yaml 2 > compose.yaml
run_block $step bash 1
attendre_cmd 120 sh -c "curl -sG http://127.0.0.1:9090/api/v1/query --data-urlencode 'query=up{job=\"memo\"}' | grep -q '\"1\"'"
touch bipeur/notifications.jsonl

step=01-astreinte/steps/02-routage.md
block $step yaml 0 > alertmanager/alertmanager.yml
run_block $step bash 0
run_block $step bash 1
n=$(compte_notif MemoLent firing)
curl -s -X POST -d '{"latence_ms": 800}' http://127.0.0.1:8080/chaos > /dev/null
attendre_notif MemoLent firing "$n"
n=$(compte_notif MemoErreurs firing)
curl -s -X POST -d '{"taux_erreur": 0.3}' http://127.0.0.1:8080/chaos > /dev/null
attendre_notif MemoErreurs firing "$n"
n=$(compte_notif MemoErreurs resolved)
curl -s -X POST -d '{}' http://127.0.0.1:8080/chaos > /dev/null
attendre_notif MemoErreurs resolved "$n" 240
