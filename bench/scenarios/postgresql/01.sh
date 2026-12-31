#!/usr/bin/env bash
# Chapitre 1 : PostgreSQL 17 en conteneur, les secrets dans .env, le schéma et 1 000 notes
source "$(dirname "$0")/lib.sh"
block 01-premiere-base/steps/01-demarrer.md yaml 0 > compose.yaml
{
  echo "POSTGRES_PASSWORD=$(openssl rand -hex 16)"
  echo "MEMO_APP_PASSWORD=$(openssl rand -hex 16)"
  echo "MEMO_LECTURE_PASSWORD=$(openssl rand -hex 16)"
  echo "REPLICATION_PASSWORD=$(openssl rand -hex 16)"
} > .env
printf '.env\nsauvegardes/\n' > .gitignore
docker compose up -d --wait
cp "$S/schema.sql" schema.sql
docker compose exec -T db psql -U admin -d memo -v ON_ERROR_STOP=1 < schema.sql > /dev/null
