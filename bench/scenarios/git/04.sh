#!/usr/bin/env bash
# Chapitre 4 : une branche, une fusion en avance rapide, une branche abandonnée
source "$(dirname "$0")/lib.sh"
git switch -q -c recherche
step=04-branches/steps/01-creer.md
block $step python 0 | insert_def "def aide():" memo.py
block $step python 1 | insert_before "    else:" memo.py
python3 memo.py ajouter "Réviser les branches Git"
python3 memo.py rechercher git | grep -q "Réviser les branches Git"
git commit -qam "Ajouter la commande rechercher"
git switch -q main
if grep -q rechercher memo.py; then echo "la recherche ne devrait pas être sur main" >&2; exit 1; fi
out=$(git merge recherche); grep -q "Fast-forward" <<< "$out"   # pas de pipe : grep -q + pipefail = SIGPIPE

git switch -q -c brouillon
sed -i 's|print(f"{numero}. {note}")|print(f"{numero}. {note.upper()}")  # MAJUSCULES|' memo.py
grep -q "MAJUSCULES" memo.py
git commit -qam "Essai : notes en majuscules"
git switch -q main
! git branch -d brouillon 2> /dev/null      # refusé : non fusionnée
git branch -D brouillon > /dev/null
