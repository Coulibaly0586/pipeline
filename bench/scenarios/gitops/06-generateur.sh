#!/usr/bin/env bash
# Projet final, parties 1 et 2 : l'ApplicationSet et les équipes alpha et beta (solution de référence)
source "$(dirname "$0")/lib.sh"
P="$(cd "$(dirname "$0")/projet" && pwd)"
mkdir -p equipes argocd
cp "$P/alpha.yaml" "$P/beta.yaml" equipes/
cp "$P/memo-equipes.yaml" argocd/memo-equipes.yaml
git add equipes argocd && git commit -qm "Équipes alpha et beta, générées par un ApplicationSet" && git push -q
kubectl apply -f argocd/memo-equipes.yaml
attendre_egal "Synced Healthy" 300 etat_app memo-alpha
attendre_egal "Synced Healthy" 300 etat_app memo-beta
attendre_egal 2 180 kubectl -n memo-beta get deployment memo-beta -o jsonpath='{.status.readyReplicas}'
