#!/usr/bin/env bash
# Projet final, parties 1 et 2 (solution de référence du banc : le cours n'en donne pas)
source "$(dirname "$0")/lib.sh"
mkdir -p manifests/projet
cp "$(dirname "$0")/projet/01-base.yaml" manifests/projet/
kubectl apply -f manifests/projet/01-base.yaml
kubectl -n projet rollout status deployment/memo --timeout=3m
for _ in $(seq 1 40); do
  curl -sf -H 'Host: projet.localhost' http://127.0.0.1:8088/sante > /dev/null && break
  sleep 3
done
