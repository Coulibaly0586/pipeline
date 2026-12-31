#!/usr/bin/env bash
# Contre-test : restaurer le dump de l'avant-veille dans une base neuve (« c'est plus simple ») : la matinée manque
source "$(dirname "$0")/lib.sh"
docker compose down -v > /dev/null 2>&1 || true
cat > compose.yaml <<'EOF'
services:
  db:
    image: postgres:17-alpine
    environment:
      POSTGRES_PASSWORD: essai
      POSTGRES_DB: ardoise
    volumes:
      - ardoise_data:/var/lib/postgresql/data
      - ./hors-site:/hors-site:ro
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres -d ardoise"]
      interval: 3s
      retries: 30
volumes:
  ardoise_data:
EOF
docker compose up -d --wait db
docker compose exec -T db pg_restore -U postgres -d ardoise --no-owner --no-acl "/hors-site/quotidien/$(dump_utilisable)" || true
q "SELECT count(*) FROM notes"
