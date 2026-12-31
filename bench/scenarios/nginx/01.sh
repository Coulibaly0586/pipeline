#!/usr/bin/env bash
# Chapitre 1 : le site statique, la page 404, le cache du navigateur et gzip
source "$(dirname "$0")/lib.sh"
step=01-statique/steps/01-site.md
block $step yaml 0 > compose.yaml
run_block $step bash 0
cp "$S/memo-01.conf" nginx/memo.conf
docker compose up -d
attendre http://127.0.0.1:8090/
