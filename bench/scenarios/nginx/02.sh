#!/usr/bin/env bash
# Chapitre 2 : trois instances de Mémo, réparties, avec reprise sur panne
source "$(dirname "$0")/lib.sh"
cp -r "$BENCH_REPO/projets/obs-memo" app          # la consigne le récupère depuis main
cp "$S/compose-02.yaml" compose.yaml
cp "$S/memo-02.conf" nginx/memo.conf
docker compose up -d --build
recharger
attendre http://127.0.0.1:8090/api/sante
