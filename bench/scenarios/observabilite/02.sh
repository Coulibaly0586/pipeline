#!/usr/bin/env bash
# Chapitre 2 : du trafic, les requêtes PromQL, puis trois règles d'enregistrement
source "$(dirname "$0")/lib.sh"
./charge.sh 150
block 02-promql/steps/01-requetes.md promql 1 > requetes.promql
attendre_valeur prometheus 'sum(rate(memo_http_requests_total{route="/notes"}[1m]))'

step=02-promql/steps/02-regles.md
block $step yaml 0 > prometheus/regles.yml
block $step yaml 1 > prometheus/prometheus.yml
docker compose exec -T prometheus promtool check rules /etc/prometheus/regles.yml
docker compose restart prometheus
attendre http://127.0.0.1:9090/api/v1/rules "memo:latence:p95_5m"
./charge.sh 50
attendre_valeur prometheus 'count(memo:requetes:taux5m)'
