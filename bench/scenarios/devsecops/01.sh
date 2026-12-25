#!/usr/bin/env bash
# Chapitre 1 : Vigie et son historique, la boîte à outils (outils.sh du cours)
source "$(dirname "$0")/lib.sh"
cp -r "$BENCH_REPO/projets/devsecops-vigie/." .
./init-historique.sh
git config user.name "Banc d'essai"
git config user.email "banc@example.org"
mkdir -p rapports
echo "rapports/" >> .gitignore
git add .gitignore && git commit -q -m "Ignore les rapports de sécurité"
block 01-introduction-devsecops/steps/02-outils.md bash 0 > outils.sh
source ./outils.sh
gitleaks version
git add outils.sh && git commit -q -m "Boîte à outils DevSecOps, versions épinglées"
