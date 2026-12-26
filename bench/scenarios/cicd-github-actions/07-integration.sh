#!/usr/bin/env bash
# Projet final, partie 1 : le dépôt du service et son workflow (solution de référence)
P="$(cd "$(dirname "$0")/projet" && pwd)"
set -euo pipefail
python3 -c "import yaml"
rm -rf ~/memo-obs-ci && mkdir -p ~/memo-obs-ci && cd ~/memo-obs-ci && git init -q -b main
# Comme la consigne, mais depuis le dépôt rejoué (la consigne télécharge depuis main)
cp "$BENCH_REPO/projets/obs-memo/memo.py" "$BENCH_REPO/projets/obs-memo/Dockerfile" .
git add . && git -c user.name=Banc -c user.email=banc@example.com commit -qm "Mémo observable, sans pipeline"
mkdir -p .github/workflows && cp "$P/workflows/ci.yml" .github/workflows/ci.yml
