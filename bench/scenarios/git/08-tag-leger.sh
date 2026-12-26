#!/usr/bin/env bash
# Chapitre 8 : le flux de pull request, puis un tag LÉGER (contre-test : il faut un tag annoté)
source "$(dirname "$0")/lib.sh"
git switch -q main
git pull -q
git switch -q -c version
step=08-equipe/steps/01-pull-request.md
block $step python 0 | insert_after 'CARNET = Path("notes.txt")' memo.py
block $step python 1 | insert_before "    else:" memo.py
[ "$(python3 memo.py --version)" = "1.0.0" ]
git commit -qam "Afficher la version de Mémo"
git push -q -u origin version
git switch -q main
git merge -q --no-ff version -m "Merge branch 'version' : afficher la version"
git push -q

git tag v1.0.0                              # léger : sans -a ni -m
git push -q origin v1.0.0
