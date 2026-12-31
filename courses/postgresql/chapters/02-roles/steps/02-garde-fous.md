---
title: Des garde-fous par rôle
points: 30
checks:
  - name: "memo_app est limité à 20 connexions"
    run: |-
      docker compose exec -T db psql -U admin -d memo -tAc "SELECT rolconnlimit FROM pg_roles WHERE rolname = 'memo_app'"
    expect:
      equals: "20"
  - name: "Une requête de memo_lecture est coupée au-delà de 30 secondes"
    run: |-
      docker compose exec -T db psql -U memo_lecture -d memo -tAc "SHOW statement_timeout"
    expect:
      equals: "30s"
  - name: "La coupure marche vraiment (une requête de 40 s de memo_lecture est annulée)"
    run: |-
      docker compose exec -T db psql -U memo_lecture -d memo -tAc "SELECT pg_sleep(40)" 2>&1 | grep -c 'canceling statement due to statement timeout'
    expect:
      equals: "1"
  - name: "Les garde-fous sont versionnés dans roles.sql"
    run: |-
      grep -ciE 'connection limit 20|statement_timeout' roles.sql
    expect:
      gt: 1
hints:
  - "ALTER ROLE memo_app CONNECTION LIMIT 20;"
  - "ALTER ROLE memo_lecture SET statement_timeout = '30s'; s'applique aux nouvelles connexions."
---

Ajoute à `roles.sql` deux garde-fous, et recharge le fichier :

- `memo_app` : au plus **20** connexions simultanées ;
- `memo_lecture` : toute requête de plus de **30 secondes** est annulée.

Le fichier doit pouvoir être **rejoué** sans erreur : un rôle qui existe déjà ne doit pas faire échouer la création (un bloc `DO`, ou `CREATE ROLE` seulement s'il n'existe pas, puis `ALTER ROLE` pour le mot de passe et les réglages).

```bash
cd ~/memo-pg
set -a; . ./.env; set +a
docker compose exec -T db psql -U admin -d memo -v ON_ERROR_STOP=1 \
  -v mdp_app="$MEMO_APP_PASSWORD" -v mdp_lecture="$MEMO_LECTURE_PASSWORD" < roles.sql
docker compose exec db psql -U memo_lecture -d memo -c "SHOW statement_timeout;"
```
