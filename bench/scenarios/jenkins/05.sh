#!/usr/bin/env bash
# Chapitre 5 : contrôles en parallèle, paquet archivé, historique limité ; puis un test cassé (rouge) et réparé (vert)
source "$(dirname "$0")/lib.sh"
cp "$S/Jenkinsfile-final" memo/Jenkinsfile
pousser "Contrôles en parallèle, paquet archivé"
[ "$(./outils/lancer.sh memo)" = SUCCESS ]

# Un test cassé, exprès
printf '\n\ndef test_casse_expres():\n    assert False, "cassé exprès"\n' >> memo/tests/test_memo.py
pousser "Un test cassé (exprès)"
[ "$(./outils/lancer.sh memo)" = FAILURE ]
git -C memo revert --no-edit HEAD > /dev/null
git -C memo push -q git://127.0.0.1:9418/memo.git main
[ "$(./outils/lancer.sh memo)" = SUCCESS ]
