#!/usr/bin/env bash
# =================================================================
#  Test des sauvegardes : une vraie base PostgreSQL, une sauvegarde,
#  des données effacées, la restauration, puis la rotation et le healthcheck.
#  Lancé par la CI ; en local : bash deploy/backup/test.sh
# =================================================================
set -euo pipefail
export MSYS_NO_PATHCONV=1 # Git Bash sous Windows : ne pas réécrire les chemins des conteneurs

IMAGE=postgres:18-alpine
ID="pipeline-backup-test-$$"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

cleanup() {
  docker rm -f "$ID-db" > /dev/null 2>&1 || true
  docker volume rm "$ID-backups" > /dev/null 2>&1 || true
  docker network rm "$ID" > /dev/null 2>&1 || true
}
trap cleanup EXIT

docker network create "$ID" > /dev/null
docker volume create "$ID-backups" > /dev/null
docker run -d --name "$ID-db" --network "$ID" -e POSTGRES_PASSWORD=test -e POSTGRES_DB=pipeline "$IMAGE" > /dev/null

psql() { docker exec -i "$ID-db" psql -U postgres -d pipeline -tAq "$@"; }
until docker exec "$ID-db" pg_isready -U postgres -d pipeline > /dev/null 2>&1; do sleep 1; done
sleep 2 # le premier démarrage redémarre le serveur une fois

# Lance backup.sh dans l'image de production, avec le script monté comme sur le serveur
run_backup() {
  docker run --rm --network "$ID" \
    -e PGHOST="$ID-db" -e PGUSER=postgres -e PGPASSWORD=test -e PGDATABASE=pipeline \
    -e METRICS_DIR=/backups/metriques "${@:2}" \
    -v "$ID-backups:/backups" -v "$SCRIPT_DIR/backup.sh:/backup.sh:ro" \
    "$IMAGE" sh /backup.sh $1
}
in_backups() { docker run --rm -v "$ID-backups:/backups" "$IMAGE" sh -c "$1"; }
# « ! commande » ne fait jamais échouer un script en set -e : on vérifie à la main
must_fail() { if "$@"; then echo "✘ aurait dû échouer : $*" >&2; exit 1; fi; }

echo "1. Des données, puis une sauvegarde"
psql -c "create table users (id serial primary key, login text); insert into users (login) values ('ada'), ('linus'), ('grace');"
run_backup once
in_backups "ls /backups/quotidiennes/*.dump" | grep -q "pipeline-.*\.dump"
in_backups "cat /backups/metriques/backup.prom" | grep -q "^pipeline_backup_last_success_timestamp_seconds [0-9]"

echo "2. Les données disparaissent, la sauvegarde les rend"
psql -c "drop table users;"
last=$(in_backups "ls -1 /backups/quotidiennes/*.dump | sort -r | head -n 1")
run_backup "restore $last"
[ "$(psql -c "select string_agg(login, ',' order by id) from users;")" = "ada,linus,grace" ]

echo "3. Rotation : seules les KEEP_DAILY plus récentes restent"
in_backups 'for d in 01 02 03 04 05 06 07 08 09; do echo vieux > /backups/quotidiennes/pipeline-2020-01-${d}_0300.dump; done'
run_backup once -e KEEP_DAILY=3
[ "$(in_backups "ls -1 /backups/quotidiennes/*.dump | wc -l" | tr -d ' ')" = "3" ]
files=$(in_backups "ls -1 /backups/quotidiennes")
echo "$files" | grep -q "pipeline-$(date -u +%Y)-"              # la sauvegarde du jour est gardée
must_fail grep -q "2020-01-0[1-7]" <<< "$files"                   # les plus anciennes sont supprimées

echo "4. Healthcheck : sain après une sauvegarde, en échec sans sauvegarde récente"
run_backup health
in_backups "echo 1000 > /backups/.derniere-reussite"
must_fail run_backup health

echo "5. Redémarrage du service : pas de nouvelle sauvegarde, la métrique est réécrite"
in_backups "date -u +%s > /backups/.derniere-reussite; rm -f /backups/metriques/backup.prom"
count=$(in_backups "ls -1 /backups/quotidiennes | wc -l")
# --init : sans lui, sh est le PID 1 du conteneur et ignore le signal d'arrêt de timeout
docker run --rm --init --network "$ID" -e PGHOST="$ID-db" -e PGUSER=postgres -e PGPASSWORD=test -e PGDATABASE=pipeline   -e METRICS_DIR=/backups/metriques -v "$ID-backups:/backups" -v "$SCRIPT_DIR/backup.sh:/backup.sh:ro"   "$IMAGE" timeout 5 sh /backup.sh schedule > /dev/null 2>&1 || true
[ "$(in_backups "ls -1 /backups/quotidiennes | wc -l")" = "$count" ]
in_backups "cat /backups/metriques/backup.prom" | grep -q "^pipeline_backup_last_size_bytes [1-9]"

echo "6. Une base injoignable : la sauvegarde échoue sans laisser de fichier partiel"
docker stop "$ID-db" > /dev/null
before=$(in_backups "ls -1A /backups/quotidiennes | wc -l")
stamp=$(in_backups "cat /backups/.derniere-reussite")
must_fail run_backup once 2> /dev/null
[ "$(in_backups "ls -1A /backups/quotidiennes | wc -l")" = "$before" ]        # aucun fichier partiel
[ "$(in_backups "cat /backups/.derniere-reussite")" = "$stamp" ]               # pas compté comme réussie

echo "✔ Sauvegarde, restauration, rotation et healthcheck fonctionnent"
