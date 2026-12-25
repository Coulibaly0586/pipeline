#!/usr/bin/env bash
# Chapitre 34 : healthcheck + depends_on, testé depuis zéro
source "$(dirname "$0")/lib.sh"

cp "$BENCH_FILES/compose34.yml" docker-compose.yml
docker compose down -v 2>/dev/null
docker compose up -d 2>/dev/null
wait_strapi compose
