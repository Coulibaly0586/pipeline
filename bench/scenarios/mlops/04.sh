#!/usr/bin/env bash
# Chapitre 4 : les tests, la barrière de promotion, la CI locale et GitHub Actions
source "$(dirname "$0")/lib.sh"
E=04-automatiser/steps
mkdir -p tests .github/workflows
block $E/01-tests.md ini 0 > pytest.ini
block $E/01-tests.md python 0 > tests/test_donnees.py
block $E/01-tests.md python 1 > tests/test_modele.py
cat "$S/tests/exercice.py" >> tests/test_modele.py          # l'exercice : le test écrit par l'élève
docker compose run --rm -T --no-deps entrainement pytest -q
block $E/02-barriere.md python 0 > entrainement/promouvoir.py
block $E/02-barriere.md bash 0 > ci.sh && chmod +x ci.sh
# Un candidat identique au champion ne le bat pas : refusé
if ./ci.sh donnees/prets.csv donnees/evaluation.csv; then echo "un candidat identique a été promu" >&2; exit 1; fi
# Le modèle au hasard : enregistré, puis refusé par la barrière
if ALGO=hasard ./ci.sh donnees/prets.csv donnees/evaluation.csv; then echo "le modèle au hasard a été promu" >&2; exit 1; fi
block $E/02-barriere.md yaml 0 > .github/workflows/modele.yml
