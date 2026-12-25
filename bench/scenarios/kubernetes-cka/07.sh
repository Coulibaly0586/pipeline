#!/usr/bin/env bash
# Chapitre 7, étape 2 : NetworkPolicy du cours
source "$(dirname "$0")/lib.sh"
block 07-rbac-networkpolicies/steps/02-networkpolicy.md yaml 0 > manifests/networkpolicy.yaml
kubectl apply -f manifests/networkpolicy.yaml
sleep 10
