#!/usr/bin/env bash
# Chapitre 1 : le projet, l'image ml-bases, le script ./py, le cadrage
source "$(dirname "$0")/lib.sh"
E=01-panorama/steps
cp -r "$BENCH_REPO/projets/ml-bases-kori/." .            # la consigne le récupère depuis main
block $E/01-environnement.md text 0 > requirements.txt
block $E/01-environnement.md dockerfile 0 > Dockerfile
docker build -q -t ml-bases . > /dev/null
block $E/01-environnement.md bash 2 | bash
cp "$S/cadrage.yaml" .
