#!/usr/bin/env bash
# Chapitre 5 : le rôle de réplication, pg_hba.conf, la réplique et sa sonde
source "$(dirname "$0")/lib.sh"
set -a; . ./.env; set +a
echo "CREATE ROLE replicateur WITH REPLICATION LOGIN PASSWORD :'mdp';" \
  | docker compose exec -T db psql -U admin -d memo -v ON_ERROR_STOP=1 -v mdp="$REPLICATION_PASSWORD" > /dev/null
docker compose exec -T db sh -c 'echo "host replication replicateur all scram-sha-256" >> "$PGDATA/pg_hba.conf"'
q "SELECT pg_reload_conf()" > /dev/null
cp "$S/compose-05.yaml" compose.yaml
docker compose up -d replique
attendre_egal streaming 180 q "SELECT state FROM pg_stat_replication"
install -m 755 "$S/retard.sh" retard.sh
./retard.sh
