## Pourquoi une réplique

Le serveur de la base tombe (disque, machine, zone) : sans réplique, l'application est arrêtée le temps de restaurer, des heures parfois. Une **réplique** reçoit en continu le WAL du serveur principal et le rejoue : elle est prête à prendre le relais en quelques secondes. En bonus, elle peut servir les **lectures** (tableaux de bord, rapports) sans charger le principal.

> ⚠️ Une réplique **ne remplace pas** les sauvegardes : un `DELETE` accidentel est répliqué en quelques millisecondes. La réplication protège d'une **panne**, les sauvegardes (et le PITR) d'une **erreur**.

## Les pièces

| Pièce | Rôle |
|---|---|
| un rôle `REPLICATION` | la réplique se connecte avec lui, rien d'autre |
| une ligne dans `pg_hba.conf` | `host replication replicateur all scram-sha-256` : les connexions de réplication sont une catégorie à part, que `host all all` ne couvre **pas** |
| `pg_basebackup -R` | copie le principal, et écrit la configuration de réplique (`standby.signal`, `primary_conninfo`) |
| un **slot** (`-C -S replique`) | le principal garde le WAL tant que la réplique ne l'a pas reçu |

Sans slot, une réplique arrêtée quelques heures peut ne plus jamais rattraper son retard : le principal a recyclé le WAL dont elle avait besoin. **Avec** un slot, attention à l'inverse : une réplique abandonnée fait grossir le WAL sur le principal jusqu'à remplir son disque. On surveille `pg_replication_slots`.

## La réplique en Compose

```yaml
  replique:
    image: postgres:17-alpine
    environment:
      PGPASSWORD: ${REPLICATION_PASSWORD:?définis REPLICATION_PASSWORD dans .env}
    entrypoint:
      - sh
      - -c
      - |
        if [ ! -s "$$PGDATA/PG_VERSION" ]; then
          pg_basebackup -h db -U replicateur -D "$$PGDATA" -R -X stream -C -S replique
        fi
        exec docker-entrypoint.sh postgres
    volumes:
      - pg_replique:/var/lib/postgresql/data
```

Au premier démarrage (volume vide), elle se copie depuis le principal ; ensuite, elle démarre simplement en réplique. `$$` : Compose remplace les `$`, le double les laisse au shell.

## Le retard

```sql
-- sur le principal : chaque réplique, son état, son retard en octets
SELECT application_name, state, pg_wal_lsn_diff(pg_current_wal_lsn(), replay_lsn) AS retard_octets
FROM pg_stat_replication;

-- sur la réplique : le temps écoulé depuis la dernière transaction rejouée
SELECT now() - pg_last_xact_replay_timestamp();
```
