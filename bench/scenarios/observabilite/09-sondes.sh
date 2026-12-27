#!/usr/bin/env bash
# Projet final, partie 1 : le blackbox exporter et le job sondes (solution de référence)
source "$(dirname "$0")/lib.sh"
P="$(cd "$(dirname "$0")/projet" && pwd)"
mkdir -p blackbox && cp "$P/blackbox.yml" blackbox/blackbox.yml
grep -q "^  blackbox:" compose.yaml || inserer_avant compose.yaml "volumes:" < "$P/compose-blackbox.yaml"
grep -q "job_name: sondes" prometheus/prometheus.yml || cat "$P/job-sondes.yaml" >> prometheus/prometheus.yml
docker compose up -d blackbox
docker compose exec -T prometheus promtool check config /etc/prometheus/prometheus.yml
docker compose restart prometheus
attendre http://127.0.0.1:9090/-/ready "" 120
attendre_valeur prometheus 'count(probe_success{job="sondes"} == 1) >= 2' 180
