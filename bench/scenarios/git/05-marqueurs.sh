#!/usr/bin/env bash
# Chapitre 5, contre-test : la fusion est commitée avec les marqueurs de conflit
source "$(dirname "$0")/lib.sh"
step=05-conflits/steps/01-diverger.md
git switch -q -c tri
eval "$(block $step bash 0 | grep '^sed ')"
git commit -qam "Trier les notes par ordre alphabétique"
git switch -q main
eval "$(block $step bash 1 | grep '^sed ')"
git commit -qam "Ignorer les lignes vides du carnet"
! git merge tri > /dev/null 2>&1           # conflit attendu
grep -q '^<<<<<<<' memo.py
git add memo.py
git commit -q --no-edit                     # marqueurs laissés dans le code
