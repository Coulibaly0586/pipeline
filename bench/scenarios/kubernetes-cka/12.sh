#!/usr/bin/env bash
# Projet final, partie 3 : PodDisruptionBudget et NetworkPolicy
source "$(dirname "$0")/lib.sh"
cp "$(dirname "$0")/projet/02-production.yaml" manifests/projet/
kubectl apply -f manifests/projet/02-production.yaml
# Comme le suggère la consigne : un drain respecte le PodDisruptionBudget, puis tout revient
kubectl drain memo-worker2 --ignore-daemonsets --delete-emptydir-data --timeout=4m
kubectl uncordon memo-worker2
# Comme la consigne : les pods ne reviennent pas seuls, un rollout restart les répartit à nouveau
kubectl -n projet rollout restart deployment/memo
kubectl -n projet rollout status deployment/memo --timeout=3m
kubectl -n memo rollout status deployment/memo --timeout=3m
kubectl -n planif rollout status deployment/rapide --timeout=3m
