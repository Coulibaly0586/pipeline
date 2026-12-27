#!/usr/bin/env bash
# Contre-test du projet final : l'application tourne, mais ni politique ni NetworkPolicy
source "$(dirname "$0")/lib.sh"
kubectl -n paiement get all
