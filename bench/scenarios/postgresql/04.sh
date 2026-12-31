#!/usr/bin/env bash
# Chapitre 4 : l'archivage du WAL, la sauvegarde de base, l'incident, la restauration à l'instant, la réparation
source "$(dirname "$0")/lib.sh"
cp "$S/compose-04.yaml" compose.yaml
docker compose up -d --wait db
docker compose exec -T -u root db chown postgres:postgres /archives
q "SELECT pg_switch_wal()" > /dev/null
docker compose exec -T db pg_basebackup -U admin -D /archives/base -Ft -z -X fetch

# L'incident, tel que le cours le fait rejouer
bash -euo pipefail -c "$(block 04-pitr/steps/02-incident.md bash 0)" > /dev/null
sleep 3

# La restauration à l'instant de incident.txt, dans sa propre instance
docker compose run --rm --no-deps --entrypoint sh restauration \
  -c 'tar -xzf /archives/base/base.tar.gz -C "$PGDATA" && touch "$PGDATA/recovery.signal"'
CIBLE="$(cat incident.txt)" docker compose --profile restauration up -d restauration
attendre_egal f 120 qs restauration "SELECT pg_is_in_recovery()"

# La réparation : les 500 notes retrouvées, recopiées dans la production
{
  echo "CREATE TEMP TABLE retrouvees (id bigint, texte text, cree_le timestamptz);"
  echo '\copy retrouvees FROM STDIN'
  qs restauration '\copy (SELECT id, texte, cree_le FROM notes WHERE id <= 500) TO STDOUT'
  echo '\.'
  echo "INSERT INTO notes (id, texte, cree_le) OVERRIDING SYSTEM VALUE SELECT id, texte, cree_le FROM retrouvees;"
} | docker compose exec -T db psql -U admin -d memo -v ON_ERROR_STOP=1 > /dev/null
q "SELECT count(*) FROM notes WHERE id <= 500"
