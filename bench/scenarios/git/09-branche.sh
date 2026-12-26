#!/usr/bin/env bash
# Projet final, partie 1 : la branche modifier, deux commits, publiée (solution de référence)
source "$(dirname "$0")/lib.sh"
R="$(dirname "$0")/projet/modifier.py"
git switch -q main && git pull -q
git switch -q -c modifier
python3 "$R" memo.py fonction
git commit -qam "Ajouter la fonction modifier"
python3 "$R" memo.py commande
git commit -qam "Ajouter la commande modifier"
git push -q -u origin modifier
