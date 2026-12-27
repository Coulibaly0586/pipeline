#!/usr/bin/env bash
# Chapitre 3 : la politique memo, vérifiée puis essayée ; AppRole pour Mémo
source "$(dirname "$0")/lib.sh"
step=03-acces/steps/01-politiques.md
mkdir -p politiques
block $step hcl 0 > politiques/memo.hcl
run_block $step bash 1
run_block $step bash 2
jeton=$(./vault token create -policy=memo -ttl=15m -field=token)
VAULT_TOKEN="$jeton" ./vault kv get -field=jeton_webhook secret/memo/config > /dev/null
VAULT_TOKEN="$jeton" ./vault kv put secret/memo/config api_cle=pirate 2>&1 | tee essai-politique.txt || true
./vault token revoke "$jeton"

step=03-acces/steps/02-approle.md
run_block $step bash 0
run_block $step bash 1
run_block $step bash 2
