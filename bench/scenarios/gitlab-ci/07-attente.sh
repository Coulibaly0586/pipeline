#!/usr/bin/env bash
# Contre-test : stats vérifie son code, mais ne construit ni ne déploie rien : l'étape 2 doit être refusée
source "$(dirname "$0")/lib.sh"
git -C stats log --oneline -1
