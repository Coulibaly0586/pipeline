#!/usr/bin/env bash
# Contre-test du chapitre 34 : avec le depends_on simple du chapitre 33,
# les vérifications doivent REFUSER l'étape.
source "$(dirname "$0")/lib.sh"

cp "$BENCH_FILES/compose33.yml" docker-compose.yml
docker compose down -v 2>/dev/null
docker compose up -d 2>/dev/null
wait_strapi compose
