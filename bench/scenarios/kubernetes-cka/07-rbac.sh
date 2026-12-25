#!/usr/bin/env bash
# Chapitre 7, étape 1 : RBAC du cours (la NetworkPolicy n'est pas encore là)
source "$(dirname "$0")/lib.sh"
block 07-rbac-networkpolicies/steps/01-rbac.md yaml 0 > manifests/rbac.yaml
kubectl apply -f manifests/rbac.yaml
