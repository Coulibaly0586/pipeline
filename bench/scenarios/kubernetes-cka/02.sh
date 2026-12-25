#!/usr/bin/env bash
# Chapitre 2 : image construite et chargée, Deployment du cours
source "$(dirname "$0")/lib.sh"
cp -r "$BENCH_REPO/projets/cicd-memo" app
docker build -q -t memo:1.0.0 app > /dev/null
kind load docker-image memo:1.0.0 --name memo
mkdir -p manifests
block 02-pods-deployments/steps/02-deployment.md yaml 0 > manifests/deployment.yaml
kubectl create namespace memo
kubectl apply -f manifests/deployment.yaml
$NS rollout status deployment/memo --timeout=180s
