#!/usr/bin/env bash
# Chapitre 3 : l'attaque par dictionnaire, puis Argon2id
source "$(dirname "$0")/lib.sh"
E=03-mots-de-passe/steps
double=$(tail -n +2 fuite/comptes.csv | cut -d, -f2 | sort | uniq -d)
grep "$double" fuite/comptes.csv | cut -d, -f1 > fuite/jumeaux.txt
solution casser.py $E/01-casser.md python 0
run_block $E/01-casser.md bash 1
run_block $E/02-argon2.md bash 0
solution comptes.py $E/02-argon2.md python 0
printf '%s' 'pirogue bleue sous la pluie' | ./labo python comptes.py creer moi comptes.json
