---
title: Monter la réplique
points: 50
checks:
  - name: "Le principal voit sa réplique, en streaming"
    run: |-
      docker compose exec -T db psql -U admin -d memo -tAc "SELECT state FROM pg_stat_replication"
    expect:
      equals: "streaming"
  - name: "La réplique est en récupération (elle rejoue le WAL)"
    run: |-
      docker compose exec -T replique psql -U admin -d memo -tAc "SELECT pg_is_in_recovery()"
    expect:
      equals: "t"
  - name: "Une note écrite sur le principal arrive sur la réplique"
    run: |-
      t="Répliquée $(date +%s%N)"; docker compose exec -T db psql -U admin -d memo -tAc "INSERT INTO notes (texte) VALUES ('$t')" > /dev/null; sleep 2; docker compose exec -T replique psql -U admin -d memo -tAc "SELECT count(*) FROM notes WHERE texte = '$t'"
    expect:
      equals: "1"
  - name: "La réplique refuse les écritures"
    run: |-
      docker compose exec -T replique psql -U admin -d memo -tAc "INSERT INTO notes (texte) VALUES ('non')" 2>&1 | grep -c 'read-only transaction'
    expect:
      equals: "1"
  - name: "Un slot de réplication protège le WAL de la réplique"
    run: |-
      docker compose exec -T db psql -U admin -d memo -tAc "SELECT slot_name || ' ' || active FROM pg_replication_slots"
    expect:
      equals: "replique true"
hints:
  - "pg_hba.conf est dans le volume du principal : docker compose exec db sh -c 'echo \"host replication replicateur all scram-sha-256\" >> \"$PGDATA/pg_hba.conf\"', puis SELECT pg_reload_conf();"
  - "La réplique échoue à se copier ? docker compose logs replique : « no pg_hba.conf entry for replication connection » veut dire que la ligne manque."
  - "Un slot qui existe déjà (essai précédent) fait échouer pg_basebackup -C : SELECT pg_drop_replication_slot('replique');"
---

Monte une réplique du principal :

1. un rôle `replicateur` (`REPLICATION`, `LOGIN`), avec un mot de passe de `.env` (`REPLICATION_PASSWORD`) ;
2. la ligne de réplication dans le `pg_hba.conf` du principal, puis rechargement de la configuration ;
3. le service `replique` de la théorie, avec son volume `pg_replique`.

```bash
cd ~/memo-pg
echo "REPLICATION_PASSWORD=$(openssl rand -hex 16)" >> .env
set -a; . ./.env; set +a
# psql ne remplace les variables (:'mdp') que dans ce qu'il lit, pas dans -c : la commande passe par l'entrée
echo "CREATE ROLE replicateur WITH REPLICATION LOGIN PASSWORD :'mdp';" \
  | docker compose exec -T db psql -U admin -d memo -v mdp="$REPLICATION_PASSWORD"
# … la ligne de pg_hba.conf, puis le service replique dans compose.yaml
docker compose up -d replique
docker compose logs -f replique          # Ctrl+C quand « started streaming WAL » apparaît
```
