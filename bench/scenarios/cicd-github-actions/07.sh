#!/usr/bin/env bash
# Projet final, parties 2 et 3 : Dependabot, puis le pipeline commité
P="$(cd "$(dirname "$0")/projet" && pwd)"
set -euo pipefail
cd ~/memo-obs-ci
cp "$P/dependabot.yml" .github/dependabot.yml
git add .github && git -c user.name=Banc -c user.email=banc@example.com commit -qm "CI/CD : lint, test de démarrage, image scannée et publiée"
