#!/usr/bin/env bash
# Chapitre 5 : le workflow du cours
source "$(dirname "$0")/lib.sh"
block 05-versions-release/steps/01-workflow.md yaml 0 > .github/workflows/ci.yml
git commit -q -am "Chapitre 5"
