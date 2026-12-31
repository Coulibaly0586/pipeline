---
title: Le DELETE de 16 h 42
points: 40
imprevu: true
checks:
  - name: "L'instance restaurée est devenue une base normale (promue)"
    run: |-
      docker compose --profile restauration exec -T restauration psql -U admin -d memo -tAc "SELECT pg_is_in_recovery()"
    expect:
      equals: "f"
  - name: "Elle contient les 500 notes supprimées, ET les notes écrites après la sauvegarde de base"
    run: |-
      docker compose --profile restauration exec -T restauration psql -U admin -d memo -tAc "SELECT count(*) FILTER (WHERE id <= 500) || ' ' || count(*) FILTER (WHERE texte LIKE 'Note de l''après-midi%') FROM notes"
    expect:
      equals: "500 50"
  - name: "La production est réparée : les 500 notes sont revenues, et rien de récent n'est perdu"
    run: |-
      docker compose exec -T db psql -U admin -d memo -tAc "SELECT count(*) FILTER (WHERE id <= 500) || ' ' || count(*) FILTER (WHERE texte = 'Écrite après l''incident') FROM notes"
    expect:
      equals: "500 1"
hints:
  - "Décompresse la sauvegarde dans le volume de restauration : docker compose run --rm --no-deps --entrypoint sh restauration -c 'tar -xzf /archives/base/base.tar.gz -C \"$PGDATA\" && touch \"$PGDATA/recovery.signal\"'"
  - "L'instant cible est dans incident.txt : CIBLE=\"$(cat incident.txt)\" docker compose --profile restauration up -d restauration"
  - "Pour réparer : \\copy (SELECT * FROM notes WHERE id <= 500) TO STDOUT depuis la restauration, puis dans la production une table temporaire et INSERT … OVERRIDING SYSTEM VALUE SELECT …"
---

> **Inès, 16 h 45 :** « Catastrophe : un collègue a lancé un DELETE sur la production en se croyant en recette. Les 500 premières notes ont disparu. Le pg_dump de cette nuit ne contient pas les notes de cet après-midi. Tu peux les récupérer **sans perdre la journée** ? »

Rejoue l'incident (des notes écrites après ta sauvegarde de base, l'instant juste avant l'erreur, le DELETE, puis une note écrite après) :

```bash
cd ~/memo-pg
docker compose exec -T db psql -U admin -d memo -c "INSERT INTO notes (texte) SELECT 'Note de l''après-midi ' || n FROM generate_series(1, 50) AS n;"
sleep 1
docker compose exec -T db psql -U admin -d memo -tAc "SELECT now()" > incident.txt     # l'instant juste avant l'erreur
sleep 1
docker compose exec -T db psql -U admin -d memo -c "DELETE FROM notes WHERE id <= 500;"
docker compose exec -T db psql -U admin -d memo -c "INSERT INTO notes (texte) VALUES ('Écrite après l''incident');"
docker compose exec -T db psql -U admin -d memo -c "SELECT pg_switch_wal();"
```

Puis, dans l'ordre de la théorie :

1. ajoute à `compose.yaml` un service `restauration` (profil `restauration`, son propre volume `pg_restau`, les archives en lecture seule, et la commande avec `restore_command`, `recovery_target_time=${CIBLE}` et `recovery_target_action=promote`) ;
2. décompresse la sauvegarde de base dans son volume, avec `recovery.signal` ;
3. démarre-la avec l'instant de `incident.txt`, et lis ses journaux ;
4. **répare la production** : copies-y les 500 notes retrouvées, sans toucher au reste.

```bash
docker compose --profile restauration logs restauration | grep -E "recovery stopping|archive recovery complete"
```
