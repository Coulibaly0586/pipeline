#!/usr/bin/env bash
# Chapitre 3 : le droit d'écrire retiré à memo_lecture (après le contre-test), les sauvegardes et leur test
source "$(dirname "$0")/lib.sh"
q "REVOKE INSERT ON notes FROM memo_lecture" > /dev/null
set -a; . ./.env; set +a
docker compose exec -T db psql -U admin -d memo -v ON_ERROR_STOP=1 \
  -v mdp_app="$MEMO_APP_PASSWORD" -v mdp_lecture="$MEMO_LECTURE_PASSWORD" < roles.sql > /dev/null
install -m 755 "$S/sauvegarder.sh" sauvegarder.sh
install -m 755 "$S/restaurer-test.sh" restaurer-test.sh
./sauvegarder.sh
./restaurer-test.sh
