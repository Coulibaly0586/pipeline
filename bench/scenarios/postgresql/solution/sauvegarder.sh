#!/usr/bin/env bash
# sauvegarder.sh : la base memo (pg_dump) et les rôles (pg_dumpall --globals-only), dans sauvegardes/
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p sauvegardes
horodatage=$(date +%Y%m%d-%H%M%S)
docker compose exec -T db pg_dump -U admin -Fc memo > "sauvegardes/memo-$horodatage.dump"
docker compose exec -T db pg_dumpall -U admin --globals-only > "sauvegardes/globals-$horodatage.sql"
echo "sauvegardes/memo-$horodatage.dump"
echo "sauvegardes/globals-$horodatage.sql"
