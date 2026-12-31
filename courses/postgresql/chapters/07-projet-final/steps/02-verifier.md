---
title: Les droits et les réglages ont suivi
points: 35
checks:
  - name: "memo_app écrit dans db18"
    run: |-
      docker compose exec -T db18 psql -U memo_app -d memo -tAc "INSERT INTO notes (texte) VALUES ('écrite en 18') RETURNING texte"
    expect:
      contains: "écrite en 18"
  - name: "memo_app ne peut toujours pas supprimer la table, ni memo_lecture écrire"
    run: |-
      a=$(docker compose exec -T db18 psql -U memo_app -d memo -tAc "DROP TABLE notes" 2>&1 | grep -c 'must be owner'); b=$(docker compose exec -T db18 psql -U memo_lecture -d memo -tAc "INSERT INTO notes (texte) VALUES ('non')" 2>&1 | grep -c 'permission denied'); echo "$a $b"
    expect:
      equals: "1 1"
  - name: "Les garde-fous des rôles ont suivi (20 connexions, 30 s)"
    run: |-
      echo "$(docker compose exec -T db18 psql -U admin -d memo -tAc "SELECT rolconnlimit FROM pg_roles WHERE rolname = 'memo_app'") $(docker compose exec -T db18 psql -U memo_lecture -d memo -tAc 'SHOW statement_timeout')"
    expect:
      equals: "20 30s"
  - name: "Le mot de passe de memo_app marche en 18 (connexion réseau)"
    run: |-
      set -a; . ./.env; set +a; docker compose run --rm --no-deps -T -e PGPASSWORD="$MEMO_APP_PASSWORD" --entrypoint psql db18 -h db18 -U memo_app -d memo -tAc 'SELECT 1' 2> /dev/null
    expect:
      equals: "1"
hints:
  - "Les réglages des rôles (CONNECTION LIMIT, ALTER ROLE … SET) sont dans la sauvegarde des rôles : s'ils manquent, les rôles n'ont pas été migrés avant la base."
---

Une migration n'est finie que **vérifiée**. Contrôle en PostgreSQL 18 tout ce que tu as mis en place depuis le début :

- `memo_app` écrit, mais ne peut pas supprimer la table ; `memo_lecture` lit, mais n'écrit pas ;
- les garde-fous des rôles (20 connexions, 30 secondes) ;
- les mots de passe (une connexion réseau, comme celle de l'application).

```bash
cd ~/memo-pg
docker compose exec db18 psql -U admin -d memo -c '\du' -c '\dp notes'
docker compose exec db18 psql -U memo_lecture -d memo -c "SHOW statement_timeout;"
```

Si quelque chose manque, ne bricole pas à la main dans db18 : corrige la procédure, recrée db18 (`docker compose rm -sf db18 && docker volume rm memo-pg_pg_data18`), et rejoue la migration. Une procédure qu'on peut rejouer est une procédure qu'on maîtrise.
