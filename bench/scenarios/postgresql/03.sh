#!/usr/bin/env bash
# Chapitre 3 : la table rendue à admin (après le contre-test), les sauvegardes et le test de restauration
source "$(dirname "$0")/lib.sh"
q "ALTER TABLE notes OWNER TO admin" > /dev/null
set -a; . ./.env; set +a
docker compose exec -T db psql -U admin -d memo -v ON_ERROR_STOP=1 \
  -v mdp_app="$MEMO_APP_PASSWORD" -v mdp_lecture="$MEMO_LECTURE_PASSWORD" < roles.sql > /dev/null
install -m 755 "$S/sauvegarder.sh" sauvegarder.sh
install -m 755 "$S/restaurer-test.sh" restaurer-test.sh
./sauvegarder.sh
./restaurer-test.sh
