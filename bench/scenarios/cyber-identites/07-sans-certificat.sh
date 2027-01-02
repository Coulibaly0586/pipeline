#!/usr/bin/env bash
# Contre-test : le proxy transmet l'en-tête du client au lieu de son propre contrôle (à refuser)
source "$(dirname "$0")/lib.sh"
cp "$S/acces_zt.py" .
run_block 07-zero-trust/steps/02-porte.md bash 0
grep -vE 'X-Poste-(Verifie|Nom)' "$S/entree.conf" > proxy/entree.conf
docker compose up -d proxy && docker compose restart proxy
