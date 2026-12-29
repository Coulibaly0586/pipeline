#!/usr/bin/env bash
# Jalon 1 : l'existant tourne avec ses notes de clients, puis l'état des lieux
source "$(dirname "$0")/lib.sh"
step=01-etat-des-lieux/steps/01-existant.md
mkdir -p ancien && cp -r "$BENCH_REPO/projets/obs-memo" ancien/app     # la consigne le récupère depuis main
block $step yaml 0 > ancien/compose.yaml
run_block $step bash 1
mkdir -p livrables && cp "$S/etat-des-lieux.md" livrables/etat-des-lieux.md
