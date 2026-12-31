#!/usr/bin/env bash
# Chapitre 4 : la liste des notes en cache, servie périmée quand Mémo tombe
source "$(dirname "$0")/lib.sh"
cp "$S/memo-04.conf" nginx/memo.conf
recharger
