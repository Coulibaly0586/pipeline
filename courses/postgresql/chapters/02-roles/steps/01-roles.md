---
title: memo_app et memo_lecture
points: 50
checks:
  - name: "memo_app lit et ajoute des notes"
    run: |-
      docker compose exec -T db psql -U memo_app -d memo -tAc "INSERT INTO notes (texte) VALUES ('écrite par memo_app') RETURNING texte"
    expect:
      contains: "écrite par memo_app"
  - name: "memo_app ne peut ni supprimer la table, ni en créer une"
    run: |-
      a=$(docker compose exec -T db psql -U memo_app -d memo -tAc "DROP TABLE notes" 2>&1 | grep -c 'must be owner'); b=$(docker compose exec -T db psql -U memo_app -d memo -tAc "CREATE TABLE intrus (x int)" 2>&1 | grep -c 'permission denied'); echo "$a $b"
    expect:
      equals: "1 1"
  - name: "memo_lecture lit, mais n'écrit pas"
    run: |-
      n=$(docker compose exec -T db psql -U memo_lecture -d memo -tAc "SELECT count(*) > 0 FROM notes"); e=$(docker compose exec -T db psql -U memo_lecture -d memo -tAc "INSERT INTO notes (texte) VALUES ('non')" 2>&1 | grep -c 'permission denied'); echo "$n $e"
    expect:
      equals: "t 1"
  - name: "Les mots de passe sont dans .env, pas dans roles.sql"
    run: |-
      grep -c '^MEMO_APP_PASSWORD=.\{16,\}' .env; grep -c ":'mdp" roles.sql; grep -cE "PASSWORD '[^']+'" roles.sql
    expect:
      matches: '^1\n[1-9][0-9]*\n0$'
  - name: "Le mot de passe de memo_app fonctionne, un faux est refusé (connexion réseau, scram-sha-256)"
    run: |-
      set -a; . ./.env; set +a; ok=$(docker compose run --rm --no-deps -T -e PGPASSWORD="$MEMO_APP_PASSWORD" --entrypoint psql db -h db -U memo_app -d memo -tAc 'SELECT 1' 2> /dev/null); ko=$(docker compose run --rm --no-deps -T -e PGPASSWORD=faux --entrypoint psql db -h db -U memo_app -d memo -tAc 'SELECT 1' 2>&1 | grep -c 'password authentication failed'); echo "$ok $ko"
    expect:
      equals: "1 1"
hints:
  - "psql -v mdp_app=\"$MEMO_APP_PASSWORD\" < roles.sql, puis PASSWORD :'mdp_app' dans le SQL."
  - "N'oublie pas GRANT USAGE ON SEQUENCE notes_id_seq : sans lui, l'INSERT échoue sur l'identité."
  - "Charger .env dans ton shell : set -a; . ./.env; set +a"
---

Écris `~/memo-pg/roles.sql`, qui crée les deux rôles de la théorie avec **exactement** leurs droits :

- `memo_app` (connexion) : lire, ajouter, modifier, supprimer des notes, rien d'autre ;
- `memo_lecture` (connexion) : lire les notes, rien d'autre ;
- leurs mots de passe viennent de `.env` (`MEMO_APP_PASSWORD`, `MEMO_LECTURE_PASSWORD`), passés à psql en variables.

```bash
cd ~/memo-pg
echo "MEMO_APP_PASSWORD=$(openssl rand -hex 16)" >> .env
echo "MEMO_LECTURE_PASSWORD=$(openssl rand -hex 16)" >> .env
set -a; . ./.env; set +a
docker compose exec -T db psql -U admin -d memo -v ON_ERROR_STOP=1 \
  -v mdp_app="$MEMO_APP_PASSWORD" -v mdp_lecture="$MEMO_LECTURE_PASSWORD" < roles.sql
docker compose exec db psql -U admin -d memo -c '\du' -c '\dp notes'
```

> Dans le conteneur, les connexions locales sont en confiance (`trust`) : `psql -U memo_app` n'y demande pas de mot de passe. Celles qui viennent du réseau, comme celles de l'application, exigent le mot de passe (`scram-sha-256`).
