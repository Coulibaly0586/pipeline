#!/usr/bin/env bash
# Contre-test : le namespace repasse en privileged : l'étape doit être refusée
source "$(dirname "$0")/lib.sh"
kubectl label namespace memo pod-security.kubernetes.io/enforce=privileged --overwrite
