#!/usr/bin/env bash
# Projet final, partie 1 : le namespace paiement et son application (solution de référence)
source "$(dirname "$0")/lib.sh"
P="$(cd "$(dirname "$0")/projet" && pwd)"
mkdir -p paiement && cp "$P"/*.yaml paiement/
kubectl apply -f paiement/paiement.yaml
kubectl -n paiement rollout status deployment/paiement --timeout=3m
# Le Service enregistre le pod prêt avec un léger décalage : attendre qu'il réponde
for _ in $(seq 1 30); do
  kubectl -n paiement exec deploy/paiement -- python3 -c "import urllib.request; urllib.request.urlopen('http://paiement/sante', timeout=3)" 2> /dev/null && break
  sleep 2
done
