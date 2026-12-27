#!/usr/bin/env bash
# Chapitre 1 : Vault en mode serveur, initialisé, descellé, puis rescellé par un redémarrage
source "$(dirname "$0")/lib.sh"
step=01-coffre/steps/01-serveur.md
run_block $step bash 0
block $step hcl 0 > config/vault.hcl
block $step yaml 0 > compose.yaml
run_block $step bash 1
docker compose up -d
attendre http://127.0.0.1:8200/v1/sys/seal-status '"storage_type":"raft"' 120
./vault version

step=01-coffre/steps/02-desceller.md
run_block $step bash 0
run_block $step bash 1
export VAULT_TOKEN=$(python3 -c "import json; print(json.load(open('init.json'))['root_token'])")
./vault token lookup > /dev/null
docker compose restart vault
desceller 1 2
