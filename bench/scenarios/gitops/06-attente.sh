#!/usr/bin/env bash
# Contre-test du projet final : alpha et beta tournent, gamma n'est pas encore arrivée
source "$(dirname "$0")/lib.sh"
kubectl -n argocd get applications
