---
title: Prouver que live-restore protège les conteneurs
points: 45
checks:
  - name: "pg-live tourne toujours"
    run: |-
      docker inspect -f '{{.State.Running}}' pg-live
    expect:
      equals: "true"
  - name: "pg-live a démarré AVANT le dernier redémarrage du daemon (il a survécu)"
    run: |-
      started=$(date -d "$(docker inspect -f '{{.State.StartedAt}}' pg-live)" +%s)
      daemon=$(date -d "$(systemctl show docker -p ActiveEnterTimestamp --value)" +%s)
      [ "$started" -lt "$daemon" ]
hints:
  - "L'ordre compte : lance pg-live d'abord, PUIS redémarre Docker."
  - "Si pg-live s'arrête au redémarrage, vérifie que live-restore vaut bien true dans docker info."
---

Lance un conteneur, puis redémarre **le daemon** :

```bash
docker run -d --name pg-live -e POSTGRES_PASSWORD=test postgres:16-alpine
docker ps --format '{{.Names}} {{.Status}}'      # Up X seconds
sudo systemctl restart docker
docker ps --format '{{.Names}} {{.Status}}'      # TOUJOURS Up : il n'a pas été tué !
```

Avec `live-restore`, on peut mettre à jour ou redémarrer Docker **sans couper les services**. Sans lui, chaque mise à jour du daemon coupe toute la stack Nourri.

### Pour aller plus loin : casser volontairement

Ajoute une virgule après `"live-restore": true,`, puis `sudo systemctl restart docker` : le daemon refuse de démarrer.

```bash
journalctl -u docker -n 20     # l'erreur JSON est écrite noir sur blanc
```

Retire la virgule et redémarre. Savoir lire ce message te fera gagner des heures.

Une fois l'étape validée : `docker rm -f pg-live`.
