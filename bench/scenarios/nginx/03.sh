#!/usr/bin/env bash
# Chapitre 3 : limitation de débit, taille maximale, en-têtes de sécurité partout, version masquée
source "$(dirname "$0")/lib.sh"
cp "$S/securite.inc" nginx/securite.inc
cp "$S/compose-03.yaml" compose.yaml
cp "$S/memo-03.conf" nginx/memo.conf
docker compose up -d
recharger
attendre http://127.0.0.1:8090/api/sante
