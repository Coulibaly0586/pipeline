#!/usr/bin/env bash
# Contre-test : PostgreSQL 16, comme le dit le LISEZMOI (la sauvegarde physique est en 17 : la base ne démarre pas)
source "$(dirname "$0")/lib.sh"
[ -f /tmp/ardoise-LISEZMOI.txt ] && cp /tmp/ardoise-LISEZMOI.txt hors-site/LISEZMOI.txt
block 02-reconstruire/steps/01-instance.md yaml 0 | sed 's/postgres:17-alpine/postgres:16-alpine/' > compose.yaml
docker compose down -v > /dev/null 2>&1 || true
docker compose run --rm --no-deps --entrypoint sh db \
  -c 'tar -xzf /hors-site/base/base.tar.gz -C "$PGDATA" && touch "$PGDATA/recovery.signal"'
docker compose up -d db > /dev/null 2>&1 || true
sleep 8
docker compose logs db 2>&1 | grep -m1 -i 'incompatible' || true
