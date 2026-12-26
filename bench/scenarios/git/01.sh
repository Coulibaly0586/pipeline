#!/usr/bin/env bash
# Chapitre 1 : configuration, premier dépôt, deux commits
source "$(dirname "$0")/lib.sh"
git config --global user.name "Banc d'essai"
git config --global user.email "banc@example.org"
git config --global init.defaultBranch main
git init -q
block 01-premier-depot/steps/02-premier-commit.md python 0 > memo.py
block 01-premier-depot/steps/02-premier-commit.md markdown 0 > README.md
git add memo.py README.md
git commit -qm "Mémo : ajouter et lister des notes"
{ echo; block 01-premier-depot/steps/03-modifier.md markdown 0; } >> README.md
git add README.md
git commit -qm "README : expliquer comment utiliser Mémo"
python3 memo.py ajouter "Apprendre Git"
python3 memo.py | grep -q "1. Apprendre Git"
