---
title: Archiver le WAL, et une sauvegarde de base
points: 40
checks:
  - name: "L'archivage est actif"
    run: |-
      docker compose exec -T db psql -U admin -d memo -tAc "SELECT current_setting('archive_mode') || ' ' || current_setting('wal_level')"
    expect:
      equals: "on replica"
  - name: "Les WAL s'archivent, sans aucun échec"
    run: |-
      docker compose exec -T db psql -U admin -d memo -tAc "SELECT pg_switch_wal()" > /dev/null; sleep 3; docker compose exec -T db psql -U admin -d memo -tAc "SELECT (archived_count > 0) || ' ' || failed_count FROM pg_stat_archiver"
    expect:
      equals: "true 0"
  - name: "Une sauvegarde de base est dans /archives/base"
    run: |-
      docker compose exec -T db sh -c 'test -s /archives/base/base.tar.gz && echo présente'
    expect:
      equals: "présente"
hints:
  - "Le volume des archives appartient à root au départ : docker compose exec -u root db chown postgres:postgres /archives"
  - "archive_mode demande un redémarrage : docker compose up -d recrée le conteneur avec la nouvelle commande."
  - "failed_count augmente ? docker compose logs db : le message d'archive_command dit pourquoi."
---

Active l'archivage du WAL dans `compose.yaml` (la commande de la théorie), avec un volume `pg_archives` monté sur `/archives`, puis prends une sauvegarde de base :

```yaml
  db:
    # … (le reste ne change pas)
    command: >-
      postgres -c wal_level=replica -c archive_mode=on
      -c "archive_command=test ! -f /archives/%f && cp %p /archives/%f"
    volumes:
      - pg_data:/var/lib/postgresql/data
      - pg_archives:/archives

volumes:
  pg_data:
  pg_archives:
```

```bash
cd ~/memo-pg
docker compose up -d --wait
docker compose exec -u root db chown postgres:postgres /archives
docker compose exec db psql -U admin -d memo -c "SELECT pg_switch_wal();"
docker compose exec db psql -U admin -d memo -c "SELECT archived_count, failed_count, last_archived_wal FROM pg_stat_archiver;"
docker compose exec db pg_basebackup -U admin -D /archives/base -Ft -z -X fetch
docker compose exec db ls -lh /archives /archives/base
```
