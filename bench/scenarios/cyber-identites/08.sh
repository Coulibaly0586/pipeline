#!/usr/bin/env bash
# Projet final : la politique, l'outil, la revue
source "$(dirname "$0")/lib.sh"
run_block 08-projet-final/steps/01-politique.md bash 0
cp "$P/matrice.csv" "$P/personnel.csv" "$P/politique.md" acces/
cp "$P/acces.py" .
run_block 08-projet-final/steps/03-revue.md bash 0
cp "$P/rapport.md" acces/
