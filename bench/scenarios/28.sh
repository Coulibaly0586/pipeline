#!/usr/bin/env bash
# Chapitre 28 : volumes nommés, preuve de persistance, volume anonyme orphelin
source "$(dirname "$0")/lib.sh"

docker rm -fv s3 >/dev/null          # fin du chapitre 27

docker network create nourri_web >/dev/null
docker network create --internal nourri_internal >/dev/null
docker volume create postgres_data >/dev/null
docker volume create strapi_uploads >/dev/null

stack() {
  docker run -d --name postgres --network nourri_internal \
    -e POSTGRES_DB=nourri -e POSTGRES_USER=nourri -e POSTGRES_PASSWORD=nourri \
    -v postgres_data:/var/lib/postgresql/data postgres:16-alpine >/dev/null
  docker run -d --name strapi --network nourri_web -p 1337:1337 "${STRAPI_ENV[@]}" \
    -v strapi_uploads:/opt/app/public/uploads nourri-strapi:1.0.0 >/dev/null
  docker network connect nourri_internal strapi
  wait_strapi
}

stack
docker exec postgres psql -U nourri -d nourri -qc \
  "create table preuve (cree timestamptz default now()); insert into preuve default values;"
sleep 2
docker rm -f strapi postgres >/dev/null
stack

docker run -d --name pg-ephemere -e POSTGRES_PASSWORD=x postgres:16-alpine >/dev/null
docker rm -f pg-ephemere >/dev/null    # sans -v : le volume anonyme reste (c'est la leçon)
