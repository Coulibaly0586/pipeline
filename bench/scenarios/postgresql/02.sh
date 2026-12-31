#!/usr/bin/env bash
# Chapitre 2 : les rôles au moindre privilège, avec leurs garde-fous
source "$(dirname "$0")/lib.sh"
cp "$S/roles.sql" roles.sql
set -a; . ./.env; set +a
docker compose exec -T db psql -U admin -d memo -v ON_ERROR_STOP=1 \
  -v mdp_app="$MEMO_APP_PASSWORD" -v mdp_lecture="$MEMO_LECTURE_PASSWORD" < roles.sql > /dev/null
