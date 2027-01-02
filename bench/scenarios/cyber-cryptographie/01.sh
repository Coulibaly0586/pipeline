#!/usr/bin/env bash
# Chapitre 1 : l'atelier, l'effet avalanche, le sceau HMAC
source "$(dirname "$0")/lib.sh"
E=01-hachage/steps
cp -r "$BENCH_REPO/projets/crypto-akwaba/." .           # la consigne le récupère depuis main
run_block $E/01-atelier.md bash 1
run_block $E/01-atelier.md bash 2
run_block $E/02-sceau.md bash 0
solution sceller.py $E/02-sceau.md python 0
run_block $E/02-sceau.md bash 1
