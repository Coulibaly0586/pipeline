---
title: Voir le montage overlay d'un conteneur en marche
points: 35
checks:
  - name: "Le conteneur pg-explore tourne"
    run: |-
      docker inspect -f '{{.State.Running}}' pg-explore
    expect:
      equals: "true"
  - name: "Un système de fichiers overlay est monté sur l'hôte"
    run: |-
      mount | grep -c overlay
    expect:
      gt: 0
hints:
  - "Chaque conteneur actif correspond à un montage overlay : si aucun n'apparaît, vérifie que pg-explore est bien démarré."
---

Lance un conteneur et regarde ce qui apparaît côté hôte :

```bash
docker run -d --name pg-explore -e POSTGRES_PASSWORD=test postgres:16-alpine
docker inspect pg-explore --format '{{.GraphDriver.Data.MergedDir}}'
mount | grep overlay | head -1
```

La ligne `overlay on …/merged type overlay (lowerdir=…,upperdir=…)` est la **vue fusionnée** que voit Postgres : les layers de l'image en lecture seule, plus sa propre couche en écriture.

Une fois l'étape validée : `docker rm -f pg-explore`. Le montage disparaît avec le conteneur.
