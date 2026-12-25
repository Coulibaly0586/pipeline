#!/usr/bin/env bash
# Chapitre 35 : .env généré, valeurs en dur remplacées, relance avec --build
source "$(dirname "$0")/lib.sh"

cp "$BENCH_FILES/env.example" .env.example
cp "$BENCH_FILES/gen-env.sh" scripts/gen-env.sh
chmod +x scripts/gen-env.sh
cp "$BENCH_FILES/gitignore" .gitignore
rm -f .env
./scripts/gen-env.sh >/dev/null

cp "$BENCH_FILES/compose35.yml" docker-compose.yml
docker compose down -v 2>/dev/null
docker compose up -d --build --quiet-pull 2>/dev/null
wait_strapi compose
wait_url --resolve strapi.nourri.localhost:443:127.0.0.1 https://strapi.nourri.localhost/api/recettes
