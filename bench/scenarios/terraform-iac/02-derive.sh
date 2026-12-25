#!/usr/bin/env bash
# Chapitre 2, étape 2 (première moitié) : la dérive est créée et constatée, pas encore corrigée
source "$(dirname "$0")/lib.sh"
mkdir -p rapports
docker rm -f memo
terraform plan -detailed-exitcode -no-color -input=false > rapports/derive.txt || code=$?
[ "${code:-0}" -eq 2 ]
