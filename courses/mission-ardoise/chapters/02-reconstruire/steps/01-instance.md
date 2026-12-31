---
title: Reconstruire la base
points: 60
checks:
  - name: "PostgreSQL tourne dans le projet Compose de ~/ardoise, en version 17"
    run: |-
      docker compose exec -T db psql -U postgres -d ardoise -tAc "SHOW server_version_num" | cut -c1-2
    expect:
      equals: "17"
  - name: "La reprise est terminée : la base est sortie de la récupération"
    run: |-
      docker compose exec -T db psql -U postgres -d ardoise -tAc "SELECT pg_is_in_recovery()"
    expect:
      equals: "f"
  - name: "Le bucket est monté en lecture seule"
    run: |-
      docker compose config --format json | python3 -c "import json, sys; v = [x for x in json.load(sys.stdin)['services']['db'].get('volumes', []) if x.get('target') == '/hors-site']; print(v[0].get('read_only', False) if v else 'non monté')"
    expect:
      equals: "True"
  - name: "Les WAL ont été rejoués : les notes d'hier matin sont là, pas seulement celles d'un dump"
    run: |-
      docker compose exec -T db psql -U postgres -d ardoise -tAc "SELECT count(*) FROM notes"
    expect:
      equals: "1200"
hints:
  - "La version vient de l'inventaire (PG_VERSION), pas du LISEZMOI. Une sauvegarde physique ne démarre qu'avec la même version majeure."
  - "Le volume doit être vide avant le tar : docker compose down -v efface un essai raté (jamais le bucket, qui n'est pas un volume)."
  - "Si la base démarre vide ou avec 1 000 notes, tu es parti d'un initdb ou d'un dump, pas de la sauvegarde de base."
---

Écris `~/ardoise/compose.yaml` : la base d'Ardoise en **PostgreSQL 17**, un volume pour ses données, et le bucket monté **en lecture seule**, d'où `restore_command` ira chercher les WAL :

```yaml
services:
  db:
    image: postgres:17-alpine
    command: postgres -c "restore_command=cp /hors-site/wal/%f %p"
    volumes:
      - ardoise_data:/var/lib/postgresql/data
      - ./hors-site:/hors-site:ro
    ports:
      - "127.0.0.1:5440:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres -d ardoise"]
      interval: 5s
      retries: 30
    restart: unless-stopped

volumes:
  ardoise_data:
```

Décompresse la sauvegarde de base dans le volume, avec `recovery.signal`, puis démarre et regarde la reprise :

```bash
cd ~/ardoise
docker compose run --rm --no-deps --entrypoint sh db \
  -c 'tar -xzf /hors-site/base/base.tar.gz -C "$PGDATA" && touch "$PGDATA/recovery.signal"'
docker compose up -d --wait db
docker compose logs db | grep -E 'restored log file|redo done|archive recovery complete|new timeline'
```

Note dans la main courante l'heure du démarrage, et le dernier segment rejoué.
