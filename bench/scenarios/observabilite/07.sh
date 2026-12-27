#!/usr/bin/env bash
# Chapitre 7 : Tempo derrière Alloy, Mémo instrumenté avec OpenTelemetry, puis TraceQL
source "$(dirname "$0")/lib.sh"
step=07-traces/steps/01-tempo.md
mkdir -p tempo
block $step yaml 0 > tempo/tempo.yaml
block $step yaml 1 | inserer_avant compose.yaml "volumes:"
block $step yaml 2 >> compose.yaml
block $step alloy 0 >> alloy/config.alloy
block $step yaml 3 >> grafana/provisioning/datasources/sources.yml
docker compose up -d
docker compose restart alloy grafana
attendre http://127.0.0.1:3200/ready ready 180

step=07-traces/steps/02-instrumenter.md
cp "$BENCH_REPO/projets/obs-memo/memo.py" app/memo.py      # la consigne le récupère depuis main
grep -q opentelemetry app/Dockerfile || block $step dockerfile 0 | inserer_avant app/Dockerfile "USER memo"
grep -q OTEL_SERVICE_NAME compose.yaml || block $step yaml 0 | inserer_apres compose.yaml "    build: ./app"
docker compose up -d --build memo
attendre http://127.0.0.1:8080/sante '"ok"'
./charge.sh 100
attendre_traces '{ resource.service.name = "memo" && name = "écrire les notes" }' 180

curl -s -X POST -d '{"latence_ms": 800, "taux_erreur": 0.3}' http://127.0.0.1:8080/chaos > /dev/null
./charge.sh 60
curl -s -X POST -d '{}' http://127.0.0.1:8080/chaos > /dev/null
block 07-traces/steps/03-traceql.md traceql 0 > requetes.traceql
attendre_traces '{ resource.service.name = "memo" && duration > 500ms }' 180
attendre_traces '{ resource.service.name = "memo" && status = error }' 180
