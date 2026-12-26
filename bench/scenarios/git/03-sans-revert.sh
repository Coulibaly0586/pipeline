#!/usr/bin/env bash
# Contre-test : le mauvais commit est là, mais pas encore annulé : l'étape revert doit être refusée
source "$(dirname "$0")/lib.sh"
[ "$(git log -1 --format=%s)" = "Ranger le carnet dans /tmp" ]
