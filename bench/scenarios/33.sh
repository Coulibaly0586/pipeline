#!/usr/bin/env bash
# Chapitre 33 : la stack complète derrière Traefik
source "$(dirname "$0")/lib.sh"

docker compose down 2>/dev/null           # fin du chapitre 32 (le volume reste)
cp "$BENCH_FILES/compose33.yml" docker-compose.yml
docker compose up -d 2>/dev/null
wait_strapi compose
wait_url --resolve nourri.localhost:443:127.0.0.1 https://nourri.localhost
