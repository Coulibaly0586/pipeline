#!/usr/bin/env bash
# Projet final, partie 2 : Camille publie (script du cours), puis la fusion avec résolution du conflit
source "$(dirname "$0")/lib.sh"
R="$(dirname "$0")/projet/recherche.py"
bash -euo pipefail -c "$(block 09-projet-final/theory.md bash 0)"
git switch -q main && git pull -q
if ! git merge -q --no-ff recherche -m "Fusionner la branche recherche (pull request)"; then
  # Résolution : la version de main (avec exporter), plus la recherche par-dessus
  git checkout --ours memo.py
  python3 "$R" memo.py
  git add memo.py
  git commit -q --no-edit
fi
grep -q "def exporter" memo.py && grep -q "def rechercher" memo.py
git push -q
