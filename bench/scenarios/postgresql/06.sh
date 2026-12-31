#!/usr/bin/env bash
# Chapitre 6 : pg_stat_statements, 200 000 notes, l'index sans bloquer, les réglages par ALTER SYSTEM
source "$(dirname "$0")/lib.sh"
cp "$S/compose-06.yaml" compose.yaml
docker compose up -d --wait db
q "CREATE EXTENSION IF NOT EXISTS pg_stat_statements" > /dev/null
bash -euo pipefail -c "$(block 06-exploitation/steps/01-index.md bash 0)" > /dev/null
docker compose exec -T db psql -U admin -d memo -v ON_ERROR_STOP=1 \
  -c "CREATE INDEX CONCURRENTLY IF NOT EXISTS notes_cree_le_idx ON notes (cree_le)" > /dev/null
q "ANALYZE notes" > /dev/null
q "ALTER SYSTEM SET log_min_duration_statement = '500ms'" > /dev/null
q "ALTER SYSTEM SET idle_in_transaction_session_timeout = '5min'" > /dev/null
q "SELECT pg_reload_conf()" > /dev/null
attendre_egal streaming 180 q "SELECT state FROM pg_stat_replication"
attendre_egal 1 120 qs replique "SELECT count(*) FROM pg_indexes WHERE indexname = 'notes_cree_le_idx'"
