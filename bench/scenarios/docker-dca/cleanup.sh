#!/usr/bin/env bash
# Supprime tout ce que le banc a créé, et seulement cela.
set -uo pipefail

[ -f memo/compose.yaml ] && docker compose -f memo/compose.yaml down -v >/dev/null 2>&1   # projet final
[ -f docker-compose.yml ] && docker compose down -v --remove-orphans >/dev/null 2>&1
docker rm -fv s3 traefik strapi postgres pg-ephemere >/dev/null 2>&1
docker rm -fv registry >/dev/null 2>&1 && docker volume rm registry_data >/dev/null 2>&1   # projet final
docker network rm nourri_web nourri_internal >/dev/null 2>&1
docker volume rm postgres_data strapi_uploads test_tmpfs nourri_postgres_data nourri_strapi_uploads >/dev/null 2>&1
docker rmi nourri-nextjs:1.0.0 nourri-strapi:1.0.0 \
  localhost:5000/nourri-nextjs:1.0.0 localhost:5000/nourri-strapi:1.0.0   registry.nourri.local:5000/memo:1.0.0 >/dev/null 2>&1
exit 0
