#!/usr/bin/env bash
# Chapitre 2 : .gitignore, un commit atomique, l'alias lg
source "$(dirname "$0")/lib.sh"
block 02-historique/steps/01-gitignore.md gitignore 0 > .gitignore
test -z "$(git status --porcelain --untracked-files=all -- notes.txt)"   # notes.txt ignoré
git add .gitignore
git commit -qm "Ignorer les notes, les caches Python et les secrets"
block 02-historique/steps/02-commit-atomique.md python 0 > memo.py
python3 memo.py ajouter "Note à supprimer"
python3 memo.py supprimer 2
[ "$(python3 memo.py)" = "1. Apprendre Git" ]
git add memo.py
git commit -qm "Ajouter la commande supprimer"
git config --global alias.lg "log --oneline --graph --decorate --all"
git lg > /dev/null
