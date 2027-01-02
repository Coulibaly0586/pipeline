#!/usr/bin/env bash
# Chapitre 4 : le registre des risques et les priorités
source "$(dirname "$0")/lib.sh"
mkdir -p risques && cp "$S/registre.csv" risques/ && cp "$S/prioriser.sh" .
run_block 04-risque/steps/02-priorites.md bash 1
