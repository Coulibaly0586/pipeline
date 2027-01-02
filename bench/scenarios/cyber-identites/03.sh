#!/usr/bin/env bash
# Chapitre 3 : les clés d'accès
source "$(dirname "$0")/lib.sh"
E=03-passkeys/steps
run_block $E/01-serveur.md bash 0
solution passkeys.py $E/01-serveur.md python 0
run_block $E/02-deploiement.md bash 0
cp "$S/choix.csv" "$S/secours.md" cles-acces/
