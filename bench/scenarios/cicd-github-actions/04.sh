#!/usr/bin/env bash
# Chapitre 4 : workflow épinglé par SHA, et Dependabot
source "$(dirname "$0")/lib.sh"
block 04-securite-pipeline/steps/01-workflow.md yaml 0 > .github/workflows/ci.yml
block 04-securite-pipeline/steps/02-dependabot.md yaml 0 > .github/dependabot.yml
git add .github && git commit -q -m "Chapitre 4"
