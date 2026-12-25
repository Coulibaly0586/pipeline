#!/usr/bin/env bash
# Chapitre 36, étape 1 : une donnée écrite avec exec, puis down (sans -v) et up
source "$(dirname "$0")/lib.sh"

docker compose exec -T postgres sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -qc "create table preuve_compose (cree timestamptz default now()); insert into preuve_compose default values;"'
sleep 2
docker compose down 2>/dev/null
docker compose up -d 2>/dev/null
wait_strapi compose
