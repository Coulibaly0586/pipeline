#!/usr/bin/env bash
# Contre-test : stats est surveillé, mais ni routé ni exercé : l'étape 2 doit être refusée
source "$(dirname "$0")/lib.sh"
docker compose ps stats
