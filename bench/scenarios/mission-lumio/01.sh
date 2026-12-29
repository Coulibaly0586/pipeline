#!/usr/bin/env bash
# Jalon 1 : Mémo tel qu'en production, puis Prometheus qui le collecte
source "$(dirname "$0")/lib.sh"
step=01-prise-de-poste/steps/01-demarrer.md
cp -r "$BENCH_REPO/projets/obs-memo" app        # la consigne le récupère depuis main
block $step yaml 0 > compose.yaml
block $step text 0 > .env
run_block $step bash 1

cp "$S/compose.yaml" compose.yaml
mkdir -p prometheus && grep -v -e '^rule_files:' -e '^  - alertes.yml' "$S/prometheus/prometheus.yml" > prometheus/prometheus.yml
docker compose up -d
attendre_egal 1 120 requete 'up{job="memo"}'
attendre_egal "$(nb_notes)" 60 requete 'memo_notes{job="memo"}'
