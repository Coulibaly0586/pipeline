#!/usr/bin/env bash
# Jalon 4 : les tests, la barrière, le workflow ; le modèle au hasard est refusé
source "$(dirname "$0")/lib.sh"
cp "$S/pytest.ini" . && cp -r "$S/tests" . && cp "$S/entrainement/promouvoir.py" entrainement/
mkdir -p .github/workflows && cp "$S/workflows/modele.yml" .github/workflows/
outil pytest -q
outil python entrainement/entrainer.py --algo hasard
if outil python entrainement/promouvoir.py "$(version_de hasard donnees/transactions.csv)"; then
  echo "la barrière a promu le modèle au hasard" >&2; exit 1
fi
commit "Tests, barrière de promotion et workflow"
