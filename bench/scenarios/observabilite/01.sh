#!/usr/bin/env bash
# Chapitre 1 : Mémo et ses métriques, Prometheus, un label ajouté à la collecte
source "$(dirname "$0")/lib.sh"
mkdir -p app && cp -r "$BENCH_REPO/projets/obs-memo/." app/      # la consigne le récupère depuis main
block 01-premiere-stack/steps/01-memo.md yaml 0 > compose.yaml
docker compose up -d --build
attendre http://127.0.0.1:8080/sante '"ok"'
curl -s -X POST -d '{"texte": "Observer plutôt que deviner"}' http://127.0.0.1:8080/notes > /dev/null

step=01-premiere-stack/steps/02-prometheus.md
mkdir -p prometheus
block $step yaml 0 > prometheus/prometheus.yml
block $step yaml 1 > compose.yaml
docker compose up -d
attendre http://127.0.0.1:9090/-/ready Ready
block $step bash 1 > charge.sh
chmod +x charge.sh
./charge.sh 50
attendre_valeur prometheus 'sum(memo_http_requests_total)'

block 01-premiere-stack/steps/03-etiquettes.md yaml 0 | remplacer prometheus/prometheus.yml "$(sed -n '/^  - job_name: memo/,$p' prometheus/prometheus.yml)"
docker compose exec -T prometheus promtool check config /etc/prometheus/prometheus.yml
docker compose restart prometheus
attendre http://127.0.0.1:9090/-/ready Ready
attendre_valeur prometheus 'count(up{job="memo",environnement="lab"})'
