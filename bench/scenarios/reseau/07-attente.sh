#!/usr/bin/env bash
# Contre-test : stats tourne et a son nom, mais le proxy ne le publie pas : l'étape 2 doit être refusée
source "$(dirname "$0")/lib.sh"
docker compose ps stats
