#!/usr/bin/env bash
# Chapitre 6 : le nonce réutilisé, puis les jetons réparés
source "$(dirname "$0")/lib.sh"
E=06-erreurs/steps
run_block $E/01-nonce.md bash 0
cp "$S/recuperer.py" .
run_block $E/01-nonce.md bash 1
run_block $E/02-jetons.md bash 1
cp "$S/jetons.py" erreurs/jetons.py
