#!/usr/bin/env bash
# Chapitre 32 : un premier Compose à deux services
source "$(dirname "$0")/lib.sh"

docker volume rm test_tmpfs >/dev/null    # fin du chapitre 31
cp "$BENCH_FILES/compose32.yml" docker-compose.yml
docker compose up -d --quiet-pull 2>/dev/null
wait_strapi compose
