#!/usr/bin/env bash
# Chapitre 5 : PostgreSQL administré par Vault, des comptes dynamiques, un bail révoqué
source "$(dirname "$0")/lib.sh"
step=05-dynamiques/steps/01-moteur.md
run_block $step bash 0
block $step yaml 0 | inserer_avant compose.yaml "volumes:"
block $step yaml 1 >> compose.yaml
run_block $step bash 1
run_block $step bash 2

step=05-dynamiques/steps/02-baux.md
{ echo; block $step hcl 0; } >> politiques/memo.hcl
run_block $step bash 0
run_block $step bash 1
./vault lease revoke "$(python3 -c "import json; print(json.load(open('identifiants.json'))['lease_id'])")"
