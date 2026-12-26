#!/usr/bin/env bash
# Projet final, partie 2 : Camille publie (script du cours), puis la fusion avec résolution du conflit
source "$(dirname "$0")/lib.sh"
R="$(dirname "$0")/projet/modifier.py"
bash -euo pipefail -c "$(block 09-projet-final/theory.md bash 0)"
git switch -q main && git pull -q
if ! git merge -q --no-ff modifier -m "Fusionner la branche modifier (pull request)"; then
  # Résolution : la version de main (avec derniere), plus modifier par-dessus
  git checkout --ours memo.py
  python3 "$R" memo.py
  git add memo.py
  git commit -q --no-edit
fi
grep -q "def derniere" memo.py && grep -q "def modifier" memo.py
git push -q
