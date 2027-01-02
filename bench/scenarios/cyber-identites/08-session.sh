#!/usr/bin/env bash
# Contre-test : un départ qui désactive le compte sans couper ses sessions ni retirer ses rôles (à refuser)
source "$(dirname "$0")/lib.sh"
run_block 08-projet-final/steps/01-politique.md bash 0
cp "$P/matrice.csv" "$P/personnel.csv" acces/
sed '/couper les sessions ouvertes/d; s/    retires = roles(a, u\["id"\])/    retires = []/' "$P/acces.py" > acces.py
grep -q 'retires = \[\]' acces.py
