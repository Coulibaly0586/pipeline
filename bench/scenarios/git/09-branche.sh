#!/usr/bin/env bash
# Projet final, partie 1 : la branche recherche, deux commits, publiée (solution de référence)
source "$(dirname "$0")/lib.sh"
R="$(dirname "$0")/projet/recherche.py"
git switch -q main && git pull -q
git switch -q -c recherche
python3 "$R" memo.py fonction
git commit -qam "Ajouter la fonction rechercher"
python3 "$R" memo.py commande
git commit -qam "Ajouter la commande rechercher"
git push -q -u origin recherche
