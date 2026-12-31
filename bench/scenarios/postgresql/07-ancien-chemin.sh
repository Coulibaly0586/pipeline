#!/usr/bin/env bash
# Contre-test : PostgreSQL 18 avec le volume monté à l'ancien emplacement (/var/lib/postgresql/data)
source "$(dirname "$0")/lib.sh"
sed 's#pg_data18:/var/lib/postgresql$#pg_data18:/var/lib/postgresql/data#' "$S/compose-final.yaml" > compose.yaml
docker compose up -d --wait db18
