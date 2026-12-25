#!/usr/bin/env bash
# Chapitre 1 : installation (somme de contrôle comprise), réseau et nginx
source "$(dirname "$0")/lib.sh"
run_block 01-providers-ressources/steps/01-installer.md bash 0
block 01-providers-ressources/steps/02-premiere-infra.md hcl 0 > main.tf
terraform fmt -check
terraform init -input=false
terraform apply -auto-approve -input=false
attendre http://127.0.0.1:8090
