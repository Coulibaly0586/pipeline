#!/usr/bin/env bash
# Chapitre 8 : le bon tag annoté, puis l'urgence avec git stash et la version 1.0.1
source "$(dirname "$0")/lib.sh"
git push -q origin :refs/tags/v1.0.0         # retire le tag léger, ici et sur le dépôt distant
git tag -d v1.0.0 > /dev/null
git tag -a v1.0.0 -m "Mémo 1.0.0 : ajouter, lister, supprimer, rechercher, exporter"
git push -q origin v1.0.0

step=08-equipe/steps/03-stash.md
block $step python 0 | insert_def "def aide():" memo.py
git stash -q
git diff --quiet
block $step python 1 | replace_line "    del notes[numero - 1]" memo.py
out=$(python3 memo.py supprimer 99 2>&1 || true)   # sort en erreur (code 1) : voulu
grep -q "Pas de note numéro 99" <<< "$out"
sed -i 's|__version__ = "1.0.0"|__version__ = "1.0.1"|' memo.py
git commit -qam "Corriger supprimer avec un numéro inexistant"
git tag -a v1.0.1 -m "Mémo 1.0.1 : correction de supprimer"
git push -q && git push -q origin v1.0.1
git stash pop -q
grep -q "def compter" memo.py
git commit -qam "Ajouter la fonction compter"
git push -q
