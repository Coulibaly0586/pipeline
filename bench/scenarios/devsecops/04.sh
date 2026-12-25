#!/usr/bin/env bash
# Chapitre 4 : règles Semgrep (du cours), rapport, patch du cours appliqué avec git apply
source "$(dirname "$0")/lib.sh"
mkdir -p semgrep
block 04-code-sast/steps/01-regles.md yaml 0 > semgrep/regles.yml
semgrep scan --config semgrep/regles.yml --metrics=off --json --output rapports/sast-avant.json app.py
block 04-code-sast/steps/02-corriger.md diff 0 > correctif-sast.diff
git apply --check correctif-sast.diff
git apply correctif-sast.diff
rm correctif-sast.diff
semgrep scan --config semgrep/regles.yml --metrics=off --error --quiet app.py
git add app.py semgrep/regles.yml
git commit -q -m "Corrige les injections SQL et de commande, et le chargement YAML"
