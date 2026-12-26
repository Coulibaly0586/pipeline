#!/usr/bin/env bash
# Retour : l'Application telle qu'elle est décrite dans Git, selfHeal compris
source "$(dirname "$0")/lib.sh"
kubectl apply -f argocd/memo-staging.yaml
attendre_egal 2 180 kubectl -n memo-staging get deployment memo-staging -o jsonpath='{.spec.replicas}'
attendre_egal "Synced Healthy" 300 etat_app memo-staging
