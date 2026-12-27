#!/usr/bin/env bash
# Chapitre 2 : KV version 2, lecture par l'API, versions, suppression et récupération
source "$(dirname "$0")/lib.sh"
step=02-kv/steps/01-ecrire.md
run_block $step bash 0
run_block $step bash 1
run_block $step bash 2

step=02-kv/steps/02-versions.md
run_block $step bash 0
./vault kv delete secret/memo/config
version=$(./vault kv metadata get -format=json secret/memo/config | python3 -c "import json, sys; print(json.load(sys.stdin)['data']['current_version'])")
./vault kv undelete -versions="$version" secret/memo/config
./vault kv get -field=api_cle secret/memo/config > /dev/null
run_block $step bash 2
block $step text 0 > historique.txt
