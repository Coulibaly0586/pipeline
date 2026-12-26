#!/usr/bin/env bash
# Chapitre 2 : compte de service sans jeton, un Secret, un compte qui ne lit que les ConfigMaps
source "$(dirname "$0")/lib.sh"
step=02-comptes-secrets/steps/01-jeton.md
block $step yaml 0 > compte.yaml
block $step yaml 1 | inserer_apres memo.yaml "      enableServiceLinks: false"
kubectl apply -f compte.yaml -f memo.yaml
kubectl -n memo rollout status deployment/memo --timeout=3m

run_block 02-comptes-secrets/steps/02-secrets.md bash 0
block 02-comptes-secrets/steps/02-secrets.md yaml 0 > lecteur.yaml
kubectl apply -f lecteur.yaml
