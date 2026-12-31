---
title: La base en PostgreSQL 18
points: 45
checks:
  - name: "db18 tourne en PostgreSQL 18"
    run: |-
      docker compose exec -T db18 psql -U admin -d memo -tAc "SELECT current_setting('server_version_num')::int / 10000"
    expect:
      equals: "18"
  - name: "Ses données sont dans son volume, monté sur /var/lib/postgresql"
    run: |-
      docker inspect -f '{{range .Mounts}}{{if eq .Type "volume"}}{{.Destination}} {{end}}{{end}}' "$(docker compose ps -q db18)"
    expect:
      matches: '(^| )/var/lib/postgresql( |$)'
  - name: "Toutes les notes de la 17 sont en 18 (jusqu'à la dernière migrée)"
    run: |-
      dernier=$(docker compose exec -T db18 psql -U admin -d memo -tAc "SELECT max(id) FROM notes WHERE texte <> 'écrite en 18'"); echo "$(docker compose exec -T db psql -U admin -d memo -tAc "SELECT count(*) FROM notes WHERE id <= ${dernier:-0}") $(docker compose exec -T db18 psql -U admin -d memo -tAc "SELECT count(*) FROM notes WHERE id <= ${dernier:-0} AND texte <> 'écrite en 18'")" | awk '{print ($1 == $2 && $1 > 0) ? "identique" : $1 " en 17, " $2 " en 18"}'
    expect:
      equals: "identique"
  - name: "L'index de la requête du jour a suivi"
    run: |-
      docker compose exec -T db18 psql -U admin -d memo -tAc "SELECT count(*) FROM pg_indexes WHERE tablename = 'notes' AND indexdef LIKE '%(cree_le)%'"
    expect:
      equals: "1"
hints:
  - "Les rôles d'abord : pg_dumpall --globals-only depuis db, rejoué dans db18 (l'erreur « role admin already exists » est normale : admin a été créé à l'initialisation)."
  - "La base : pg_dump -U admin -Fc memo depuis db, puis pg_restore -U admin -d memo dans db18 (la base memo y existe déjà, créée par POSTGRES_DB)."
  - "Un tuyau direct, sans fichier intermédiaire : docker compose exec -T db pg_dump … | docker compose exec -T db18 pg_restore …"
---

Ajoute à `compose.yaml` un service `db18`, l'instance cible, à côté de `db` :

- l'image `postgres:18-alpine`, les mêmes variables `POSTGRES_*`, le même contrôle de santé ;
- son propre volume, `pg_data18`, monté au **nouvel** emplacement (la théorie) ;
- le port `127.0.0.1:5434` ;
- `pg_stat_statements` chargé au démarrage.

Puis migre, dans l'ordre : les rôles, puis la base.

```bash
cd ~/memo-pg
docker compose up -d --wait db18
docker compose exec -T db pg_dumpall -U admin --globals-only | docker compose exec -T db18 psql -U admin -d postgres
# … la base, puis les vérifications
docker compose exec db18 psql -U admin -d memo -c "SELECT version();" -c "SELECT count(*) FROM notes;"
```
