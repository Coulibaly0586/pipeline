#!/usr/bin/env bash
# Chapitre 7 : la décision, puis la porte d'entrée
source "$(dirname "$0")/lib.sh"
E=07-zero-trust/steps
solution acces_zt.py $E/01-decision.md python 0
run_block $E/02-porte.md bash 0
solution entree.conf $E/02-porte.md nginx 0
mv entree.conf proxy/entree.conf
run_block $E/02-porte.md bash 1
