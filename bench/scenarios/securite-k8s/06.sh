#!/usr/bin/env bash
# Projet final, parties 2 et 3 : la politique, la NetworkPolicy, puis le compte de déploiement
source "$(dirname "$0")/lib.sh"
for _ in $(seq 1 24); do kubectl apply -f paiement/garde-fous.yaml && break; sleep 5; done
attendre_egal true 180 politique_prete paiement-lecture-seule
kubectl apply -f paiement/deployeur.yaml
