#!/usr/bin/env bash
# Chapitre 2, étape 1 : toute l'infrastructure de Mémo
source "$(dirname "$0")/lib.sh"
cp -r "$BENCH_REPO/projets/cicd-memo" app
block 02-plan-apply-derive/steps/01-memo.md nginx 0 > nginx.conf
block 02-plan-apply-derive/steps/01-memo.md hcl 0 > main.tf
terraform fmt -check
terraform apply -auto-approve -input=false
attendre http://127.0.0.1:8090/sante
