#!/usr/bin/env bash
# Projet final, partie 1 : le namespace paiement et son application (solution de référence)
source "$(dirname "$0")/lib.sh"
P="$(cd "$(dirname "$0")/projet" && pwd)"
mkdir -p paiement && cp "$P"/*.yaml paiement/
kubectl apply -f paiement/paiement.yaml
kubectl -n paiement rollout status deployment/paiement --timeout=3m
