#!/usr/bin/env bash
# Chapitre 1 : le projet, l'image d'entraînement figée, le script reproductible
source "$(dirname "$0")/lib.sh"
E=01-reproductible/steps
cp -r "$BENCH_REPO/projets/mlops-kori/." .            # la consigne le récupère depuis main
git init -q
printf 'UID=%s\nGID=%s\n' "$(id -u)" "$(id -g)" > .env
printf 'modeles/\njournal/\n*.pkl\nrapport_derive.json\n' > .gitignore
sha256sum donnees/*.csv > donnees/SHA256SUMS
mkdir -p entrainement
block $E/01-environnement.md text 0 > entrainement/requirements.txt
block $E/01-environnement.md dockerfile 0 > entrainement/Dockerfile
docker build -q -t kori-entrainement entrainement > /dev/null
executer python notebook_aicha.py
block $E/02-script.md python 0 > entrainement/entrainer.py
executer python entrainement/entrainer.py
