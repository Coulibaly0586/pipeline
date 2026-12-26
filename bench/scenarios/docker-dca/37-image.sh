#!/usr/bin/env bash
# Projet final, parties 1 et 2 : l'image (solution de référence), puis le registre
source "$(dirname "$0")/lib.sh"
# Comme l'élève, mais le code vient du dépôt rejoué (la consigne le télécharge depuis main)
mkdir -p ~/nourri/memo && cp "$BENCH_REPO/projets/obs-memo/memo.py" ~/nourri/memo/
cp "$(dirname "$0")/projet/Dockerfile" "$(dirname "$0")/projet/compose.yaml" ~/nourri/memo/
cp "$(dirname "$0")/projet/dockerignore" ~/nourri/memo/.dockerignore
docker build -q -t registry.nourri.local:5000/memo:1.0.0 ~/nourri/memo
docker push -q registry.nourri.local:5000/memo:1.0.0
