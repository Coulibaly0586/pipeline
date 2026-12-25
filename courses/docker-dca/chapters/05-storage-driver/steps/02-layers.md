---
title: Retrouver les layers de l'image Postgres
points: 25
checks:
  - name: "L'image postgres:16-alpine est présente"
    run: |-
      docker image inspect postgres:16-alpine
  - name: "Elle est composée de plusieurs layers"
    run: |-
      docker image inspect postgres:16-alpine --format '{{len .RootFS.Layers}}'
    expect:
      gt: 1
hints:
  - "Si l'image a disparu, retélécharge-la : docker pull postgres:16-alpine"
---

```bash
docker image inspect postgres:16-alpine --format '{{len .RootFS.Layers}} layers'
docker image inspect postgres:16-alpine --format '{{json .GraphDriver.Data}}' | python3 -m json.tool
```

Avec overlay2, tu vois `LowerDir` (les layers en lecture seule, séparés par `:`), `UpperDir`, `WorkDir` et `MergedDir`. Ce sont exactement les étages du schéma de la théorie.

> Si `GraphDriver` est vide : c'est le containerd image store, normal sur un Docker très récent.
