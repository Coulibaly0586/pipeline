#!/usr/bin/env bash
# Chapitre 4 : Loki et Alloy, puis des erreurs retrouvées en LogQL
source "$(dirname "$0")/lib.sh"
step=04-logs-loki/steps/01-loki-alloy.md
mkdir -p alloy
block $step alloy 0 > alloy/config.alloy
block $step yaml 0 >> grafana/provisioning/datasources/sources.yml
block $step yaml 1 > compose.yaml
docker compose up -d
docker compose restart grafana
attendre http://127.0.0.1:3100/ready ready 180
./charge.sh 100
attendre_valeur loki 'sum(count_over_time({service="memo"}[1h]))' 180

curl -s -X POST -d '{"taux_erreur": 0.3}' http://127.0.0.1:8080/chaos > /dev/null
./charge.sh 200
curl -s -X POST -d '{}' http://127.0.0.1:8080/chaos > /dev/null
block 04-logs-loki/steps/02-logql.md logql 1 > requetes.logql
attendre_valeur loki 'sum(count_over_time({service="memo"} | json | code >= 500 [1h]))' 180
