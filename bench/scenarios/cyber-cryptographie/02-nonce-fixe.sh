#!/usr/bin/env bash
# Contre-test : un nonce fixe dans le coffre (l'étape doit être refusée)
source "$(dirname "$0")/lib.sh"
E=02-symetrique/steps
run_block $E/01-coffre.md bash 0
sed 's/nonce = secrets.token_bytes(12)/nonce = bytes(12)/' "$S/coffre.py" > coffre.py
./labo python coffre.py chiffrer donnees/patients.csv coffre/patients.enc
