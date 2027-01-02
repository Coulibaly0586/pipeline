#!/usr/bin/env bash
# Chapitre 5 : les règles, l'API, puis la règle d'export
source "$(dirname "$0")/lib.sh"
E=05-roles/steps
solution droits.py $E/01-regles.md python 0
run_block $E/02-api.md bash 0
run_block $E/02-api.md bash 1
cp "$S/droits-export.py" droits.py
