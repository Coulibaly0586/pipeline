#!/usr/bin/env bash
# restaurer-test.sh : restaure la dernière sauvegarde dans memo_restauree, et compare avec la production
set -euo pipefail
cd "$(dirname "$0")"
dump=$(ls -t sauvegardes/memo-*.dump | head -n 1)
docker compose exec -T db dropdb -U admin --if-exists memo_restauree
docker compose exec -T db createdb -U admin memo_restauree
docker compose exec -T db pg_restore -U admin -d memo_restauree < "$dump"
restaure=$(docker compose exec -T db psql -U admin -d memo_restauree -tAc "SELECT count(*) FROM notes")
production=$(docker compose exec -T db psql -U admin -d memo -tAc "SELECT count(*) FROM notes")
if [ "$restaure" != "$production" ]; then
  echo "restauration fausse : $restaure notes restaurées, $production en production" >&2
  exit 1
fi
echo "restauration vérifiée : $restaure notes (production : $production)"
