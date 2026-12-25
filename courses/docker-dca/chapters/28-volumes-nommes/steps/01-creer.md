---
title: Créer les volumes de Nourri
points: 15
checks:
  - name: "Le volume postgres_data existe"
    run: |-
      docker volume inspect -f '{{.Driver}}' postgres_data
    expect:
      equals: "local"
  - name: "Le volume strapi_uploads existe"
    run: |-
      docker volume inspect -f '{{.Driver}}' strapi_uploads
    expect:
      equals: "local"
hints:
  - "Les réseaux nourri_web et nourri_internal du chapitre 22 servent aussi dans ce chapitre : recrée-les s'ils ont été supprimés."
---

```bash
docker volume create postgres_data
docker volume create strapi_uploads
docker volume inspect postgres_data      # Mountpoint : /var/lib/docker/volumes/postgres_data/_data
```

Ce chapitre utilise aussi les réseaux du module Réseau. S'ils n'existent plus :

```bash
docker network create nourri_web
docker network create --internal nourri_internal
```
