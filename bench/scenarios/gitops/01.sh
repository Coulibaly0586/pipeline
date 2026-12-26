#!/usr/bin/env bash
# Chapitre 1 : outils, cluster kind, image de Mémo chargée, chart écrit et installé
source "$(dirname "$0")/lib.sh"
run_block 01-chart-helm/steps/01-cluster.md bash 0
cp -r "$BENCH_REPO/projets/obs-memo" app                          # la consigne le récupère depuis main
block 01-chart-helm/steps/01-cluster.md yaml 0 > kind.yaml
kind create cluster --config kind.yaml --wait 120s
docker build -q -t memo:2.0.0 app/
kind load docker-image memo:2.0.0 --name gitops

step=01-chart-helm/steps/02-chart.md
mkdir -p charts/memo/templates
block $step yaml 0 > charts/memo/Chart.yaml
block $step yaml 1 > charts/memo/values.yaml
block $step yaml 2 > charts/memo/templates/deployment.yaml
block $step yaml 3 > charts/memo/templates/service.yaml
helm lint charts/memo
helm install memo charts/memo -n memo --create-namespace --wait --timeout 3m
attendre http://127.0.0.1:8090/sante '"ok"'
