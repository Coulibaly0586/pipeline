#!/usr/bin/env bash
# Chapitre 6 : Transit (chiffrement, rotation, rewrap) et le journal d'audit
source "$(dirname "$0")/lib.sh"
step=06-transit-audit/steps/01-transit.md
run_block $step bash 0
{ echo; block $step hcl 0; } >> politiques/memo.hcl
run_block $step bash 1
run_block $step bash 2

step=06-transit-audit/steps/02-audit.md
run_block $step bash 0
sleep 15      # l'agent relit les secrets toutes les 10 secondes : ses lectures arrivent dans le journal
run_block $step bash 2
