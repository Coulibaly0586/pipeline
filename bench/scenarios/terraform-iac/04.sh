#!/usr/bin/env bash
# Chapitre 4 : base PostgreSQL du state, puis migration du state
source "$(dirname "$0")/lib.sh"
run_block 04-state-distant/steps/01-postgres.md bash 0
for _ in $(seq 1 30); do docker exec tfstate pg_isready -U terraform -d tfstate > /dev/null 2>&1 && break; sleep 2; done
block 04-state-distant/steps/02-migrer.md hcl 0 > backend.tf
source ./backend.env
terraform init -migrate-state -force-copy -input=false
rm -f terraform.tfstate terraform.tfstate.backup
