#!/usr/bin/env bash
# Supprime tout ce que le banc a créé, et seulement cela.
set -uo pipefail

[ -f docker-compose.yml ] && docker compose down -v --remove-orphans >/dev/null 2>&1
docker rm -fv s3 traefik strapi postgres pg-ephemere >/dev/null 2>&1
docker network rm nourri_web nourri_internal >/dev/null 2>&1
docker volume rm postgres_data strapi_uploads test_tmpfs nourri_postgres_data nourri_strapi_uploads >/dev/null 2>&1
docker rmi nourri-nextjs:1.0.0 nourri-strapi:1.0.0 \
  localhost:5000/nourri-nextjs:1.0.0 localhost:5000/nourri-strapi:1.0.0 >/dev/null 2>&1
exit 0
