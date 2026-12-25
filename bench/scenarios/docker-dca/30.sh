#!/usr/bin/env bash
# Chapitre 30 : fin de la stack manuelle, puis le nettoyage pas à pas du cours
source "$(dirname "$0")/lib.sh"

docker rm -f traefik strapi postgres >/dev/null
docker network rm nourri_web nourri_internal >/dev/null

docker container prune -f >/dev/null
docker image prune -f >/dev/null
docker rmi nourri-nextjs:naive nourri-nextjs:cache nourri-nextjs:builder nourri-strapi:naive >/dev/null 2>&1 || true
# docker builder prune : sauté exprès, le chapitre 35 reconstruit les images avec le cache
docker volume prune -f >/dev/null
docker volume rm postgres_data strapi_uploads >/dev/null
