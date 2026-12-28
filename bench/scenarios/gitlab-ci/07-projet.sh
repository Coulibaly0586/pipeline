#!/usr/bin/env bash
# Projet final, étape 1 : root/stats et un pipeline qui vérifie (solution de référence)
source "$(dirname "$0")/lib.sh"
P="$(cd "$(dirname "$0")/projet" && pwd)"
mkdir -p stats && cp -r "$BENCH_REPO/projets/obs-memo/." stats/
cp "$P/stats-ci-verifier.yml" stats/.gitlab-ci.yml
bash -euo pipefail "$P/projet.sh"
attendre_pipeline "$(git -C stats rev-parse HEAD)" success main stats
