#!/usr/bin/env bash
# Jalon 1 : les données figées et versionnées, puis le cadrage
source "$(dirname "$0")/lib.sh"
P="$BENCH_REPO/projets/mission-sika"                 # la consigne le récupère depuis main
cp -r "$P/donnees" . && mkdir -p outils && cp "$P/envoyer_lot.py" outils/ && cp "$P/README.md" donnees/LISEZMOI.md
git init -q
(cd donnees && sha256sum *.csv > SHA256SUMS && sha256sum -c --quiet SHA256SUMS)
commit "Données de Sika et leurs empreintes"
mkdir -p livrables && cp "$S/livrables/cadrage.md" livrables/
commit "Cadrage"
