#!/usr/bin/env bash
# retard.sh : l'état et le retard de la réplique (code 1 si elle ne suit plus)
set -euo pipefail
cd "$(dirname "$0")"
ligne=$(docker compose exec -T db psql -U admin -d memo -tAc \
  "SELECT state || ' ' || pg_wal_lsn_diff(pg_current_wal_lsn(), replay_lsn)::bigint FROM pg_stat_replication LIMIT 1")
if [ -z "$ligne" ]; then
  echo "aucune réplique ne suit le principal" >&2
  exit 1
fi
read -r etat octets <<< "$ligne"
secondes=$(docker compose exec -T replique psql -U admin -d memo -tAc \
  "SELECT round(coalesce(extract(epoch FROM now() - pg_last_xact_replay_timestamp()), 0)::numeric, 1)")
echo "replique : $etat, $octets octets de retard, $secondes s"
