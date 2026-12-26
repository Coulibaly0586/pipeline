#!/usr/bin/env bash
# Chapitre 4 : scan Trivy de l'image, puis seuls les registres de l'équipe
source "$(dirname "$0")/lib.sh"
run_block 04-images/steps/01-trivy.md bash 0
run_block 04-images/steps/01-trivy.md bash 1

block 04-images/steps/02-registres.md yaml 0 > registres.yaml
kubectl apply -f registres.yaml
attendre_egal True 180 politique_prete registres-autorises
kubectl -n memo rollout restart deployment/memo
kubectl -n memo rollout status deployment/memo --timeout=3m
