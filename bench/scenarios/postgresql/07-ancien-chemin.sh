#!/usr/bin/env bash
# Contre-test : PostgreSQL 18 avec le volume à l'ancien emplacement (/var/lib/postgresql/data) : il refuse de démarrer
source "$(dirname "$0")/lib.sh"
sed 's#pg_data18:/var/lib/postgresql$#pg_data18:/var/lib/postgresql/data#' "$S/compose-final.yaml" > compose.yaml
docker compose up -d --wait db18 || true      # l'image 18 refuse de démarrer : c'est le but
