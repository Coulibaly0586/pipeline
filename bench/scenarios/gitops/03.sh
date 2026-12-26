#!/usr/bin/env bash
# Chapitre 3 : serveur Git en SSH, dépôt poussé, Argo CD, première Application synchronisée
source "$(dirname "$0")/lib.sh"
step=03-argocd/steps/01-depot.md
run_block $step bash 0
block $step dockerfile 0 > depot-git/Dockerfile
run_block $step bash 1
body=$(block $step bash 2)
bash -euo pipefail -c "${body/git push -u origin main/}"     # le push attend que le serveur réponde
attendre_depot
git push -u origin main

run_block 03-argocd/steps/02-installer-argocd.md bash 0
run_block 03-argocd/steps/02-installer-argocd.md bash 1

step=03-argocd/steps/03-application.md
mkdir -p argocd
block $step yaml 0 > argocd/memo-staging.yaml
kubectl apply -f argocd/memo-staging.yaml
attendre_egal "OutOfSync Missing" 180 etat_app memo-staging
kubectl -n argocd patch application memo-staging --type merge -p '{"operation": {"initiatedBy": {"username": "eleve"}, "sync": {"revision": "main", "syncOptions": ["CreateNamespace=true"]}}}'
attendre_egal "Synced Healthy" 300 etat_app memo-staging
attendre http://127.0.0.1:8091/sante '"ok"'
git add argocd && git commit -qm "Argo CD : l'Application de staging" && git push -q
