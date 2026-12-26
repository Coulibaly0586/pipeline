#!/usr/bin/env bash
# Chapitre 6, contre-test : la branche est livrée avec son commit « fixup! » non fondu
source "$(dirname "$0")/lib.sh"
git switch -q -c export
step=06-rebase/steps/01-rebase.md
block $step python 0 | insert_def "def aide():" memo.py
block $step python 1 | insert_before "    else:" memo.py
git commit -qam "Ajouter l'export en Markdown"
git switch -q main
echo "Licence : MIT" >> README.md
git commit -qam "README : préciser la licence"
git switch -q export
git rebase -q main

eval "$(block 06-rebase/steps/02-autosquash.md bash 0 | grep '^sed ')"
python3 memo.py exporter | head -n 1 | grep -q "# Mes notes"
git commit -qa --fixup HEAD
git switch -q main
git merge -q export                         # livré sans autosquash
