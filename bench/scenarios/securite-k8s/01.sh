#!/usr/bin/env bash
# Chapitre 1 : cluster, namespace en restricted, Mémo durci
source "$(dirname "$0")/lib.sh"
# Les outils viennent du cours Kubernetes (même procédure que le chapitre 1 du cours GitOps)
if [ "$(kind version 2> /dev/null | cut -d' ' -f2)" != "v0.33.0" ]; then
  python3 "$BENCH_REPO/bench/block.py" gitops 01-chart-helm/steps/01-cluster.md bash 0 | bash -euo pipefail
fi
cp -r "$BENCH_REPO/projets/obs-memo" app                          # la consigne le récupère depuis main
kind create cluster --name secu --wait 120s
docker build -q -t memo:2.0.0 app/
kind load docker-image memo:2.0.0 --name secu

block 01-pod-security/steps/01-namespace.md yaml 0 > namespace.yaml
kubectl apply -f namespace.yaml
block 01-pod-security/steps/02-memo-durci.md yaml 0 > memo.yaml
kubectl apply --dry-run=server -f memo.yaml
kubectl apply -f memo.yaml
kubectl -n memo rollout status deployment/memo --timeout=3m
