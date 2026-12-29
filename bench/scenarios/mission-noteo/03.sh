#!/usr/bin/env bash
# Jalon 3 : le chart, aux exigences de l'entreprise, puis l'installation de recette
source "$(dirname "$0")/lib.sh"
mkdir -p depot/charts && cp -r "$S/chart" depot/charts/memo
helm lint depot/charts/memo
run_block 03-chart/steps/02-recette.md bash 0
