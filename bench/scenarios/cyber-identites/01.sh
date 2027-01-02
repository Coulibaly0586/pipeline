#!/usr/bin/env bash
# Chapitre 1 : l'atelier, la revue des comptes, les décisions
source "$(dirname "$0")/lib.sh"
E=01-identite/steps
cp -r "$BENCH_REPO/projets/identites-akwaba/." .           # la consigne le récupère depuis main
run_block $E/01-revue.md bash 1
solution revue.py $E/01-revue.md python 0
run_block $E/01-revue.md bash 2
cp "$S/decisions.csv" revue/
echo adjoua > revue/incident.txt
