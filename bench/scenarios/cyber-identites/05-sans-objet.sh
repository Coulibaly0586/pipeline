#!/usr/bin/env bash
# Contre-test : le rôle suffit, le dossier n'est pas vérifié (l'étape doit être refusée)
source "$(dirname "$0")/lib.sh"
run_block 05-roles/steps/02-api.md bash 0 || true
sed 's/return dossier\["medecin"\] == qui\["compte"\]/return True/' "$S/droits-export.py" > droits.py
[ "$(grep -c 'return True' droits.py)" = 2 ]
