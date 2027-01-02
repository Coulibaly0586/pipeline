#!/usr/bin/env bash
# Projet final : les quatre corrections, puis le rapport
source "$(dirname "$0")/lib.sh"
empreinte=$(echo "trois mangues au soleil 27" | python3 outils/hacher.py)
regler mot_de_passe null && regler mot_de_passe_hash "\"$empreinte\""
regler essais_max 5 && regler entetes_securite true
sleep 1
[ "$(curl -s -u 'admin:trois mangues au soleil 27' http://127.0.0.1:8040/export/patients.csv | wc -l)" -eq 1201 ]   # le nouveau mot de passe ouvre
cp "$P/rapport.md" audit/
