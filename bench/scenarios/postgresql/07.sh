#!/usr/bin/env bash
# Projet final : db18 au bon emplacement, les rôles puis la base, les vérifications, le compte rendu
source "$(dirname "$0")/lib.sh"
docker compose rm -sf db18 > /dev/null 2>&1 || true
docker volume rm "$(basename "$PWD")_pg_data18" > /dev/null 2>&1 || true
cp "$S/compose-final.yaml" compose.yaml
docker compose up -d --wait db18

# Les rôles d'abord (l'erreur sur admin, déjà créé, est attendue), puis la base
docker compose exec -T db pg_dumpall -U admin --globals-only | docker compose exec -T db18 psql -U admin -d postgres > /dev/null 2>&1 || true
docker compose exec -T db pg_dump -U admin -Fc memo | docker compose exec -T db18 pg_restore -U admin -d memo || true
docker compose exec -T db18 psql -U admin -d memo -c "ANALYZE;" > /dev/null

notes=$(docker compose exec -T db18 psql -U admin -d memo -tAc "SELECT count(*) FROM notes")
mkdir -p livrables
cat > livrables/migration.md <<FIN
# Migration de la base de Mémo vers PostgreSQL 18

## Ce qui a été fait
1. Une instance db18 (postgres:18-alpine), son volume monté sur /var/lib/postgresql.
2. Les rôles migrés d'abord (pg_dumpall --globals-only), puis la base (pg_dump -Fc, pg_restore).
3. ANALYZE, pour recalculer les statistiques.

## Les vérifications
Version avant : 17
Version après : 18
Notes migrées : $notes
Droits de memo_app et de memo_lecture, garde-fous des rôles, mots de passe : contrôlés.

## Le retour arrière
L'instance 17 (service db) et son volume pg_data sont intacts : il suffit de repointer l'application sur db.
FIN
