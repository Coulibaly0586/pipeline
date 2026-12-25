#!/usr/bin/env bash
# Chapitre 6 : action composite, workflow réutilisable et workflow principal du cours
source "$(dirname "$0")/lib.sh"
mkdir -p .github/actions/preparer-python
block 06-reutilisable/steps/01-refactoriser.md yaml 0 > .github/actions/preparer-python/action.yml
block 06-reutilisable/steps/01-refactoriser.md yaml 1 > .github/workflows/tests.yml
block 06-reutilisable/steps/01-refactoriser.md yaml 2 > .github/workflows/ci.yml
git add .github && git commit -q -m "Chapitre 6"
