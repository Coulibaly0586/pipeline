#!/usr/bin/env bash
# Chapitre 1 : le projet, ses tests, le premier workflow du cours
source "$(dirname "$0")/lib.sh"
cp -r "$BENCH_REPO/projets/cicd-memo/." .
python3 -m unittest discover -s tests
git init -q -b main
git config user.name "Banc d'essai" && git config user.email "banc@example.org"
git add . && git commit -q -m "Mémo : code, tests et Dockerfile"
mkdir -p .github/workflows
block 01-premier-pipeline/steps/02-workflow.md yaml 0 > .github/workflows/ci.yml
git add .github && git commit -q -m "CI : tests à chaque push"
