---
title: Surveiller le retard
points: 30
checks:
  - name: "retard.sh affiche le retard de la réplique, en octets et en secondes"
    run: |-
      ./retard.sh 2>&1 | tail -n 1
    expect:
      matches: '^replique : streaming, [0-9]+ octets de retard, [0-9]+(\.[0-9]+)? s$'
  - name: "En temps normal, le retard est faible (moins de 1 Mo)"
    run: |-
      ./retard.sh 2>&1 | tail -n 1 | grep -oE '[0-9]+ octets' | awk '{print ($1 < 1048576) ? "faible" : $1 " octets"}'
    expect:
      equals: "faible"
  - name: "Réplique arrêtée : le script le dit, avec le code 1"
    run: |-
      docker compose stop replique > /dev/null 2>&1; sleep 2; ./retard.sh > /dev/null 2>&1; code=$?; docker compose start replique > /dev/null 2>&1; sleep 4; echo "code=$code"
    expect:
      equals: "code=1"
hints:
  - "Sur le principal : SELECT application_name, state, pg_wal_lsn_diff(pg_current_wal_lsn(), replay_lsn) FROM pg_stat_replication;"
  - "Sur la réplique : SELECT coalesce(extract(epoch FROM now() - pg_last_xact_replay_timestamp()), 0);"
  - "Aucune ligne dans pg_stat_replication : la réplique ne suit plus, exit 1."
---

Écris `~/memo-pg/retard.sh`, la sonde de réplication de l'équipe. Elle affiche, en dernière ligne :

```text
replique : streaming, 0 octets de retard, 1.5 s
```

- l'état et le retard en octets viennent du **principal** (`pg_stat_replication`) ;
- le retard en secondes vient de la **réplique** (temps depuis la dernière transaction rejouée) ;
- si la réplique ne suit plus (aucune ligne dans `pg_stat_replication`) : un message sur la sortie d'erreur et le code **1**.

```bash
cd ~/memo-pg
chmod +x retard.sh
./retard.sh
docker compose stop replique; ./retard.sh; echo "code : $?"; docker compose start replique
```

> Le retard en secondes grandit quand il n'y a **aucune écriture** sur le principal : la dernière transaction rejouée est simplement ancienne. C'est le retard en **octets** qui dit si la réplique est vraiment à la traîne.
