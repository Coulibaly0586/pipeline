---
title: Brancher un conteneur sur un deuxième réseau
points: 20
checks:
  - name: "pg-net est sur deux réseaux (deux endpoints)"
    run: |-
      docker inspect -f '{{len .NetworkSettings.Networks}}' pg-net
    expect:
      equals: "2"
hints:
  - "docker network connect <réseau> <conteneur> : le réseau d'abord, le conteneur ensuite."
---

Comme Strapi dans le schéma de la théorie, un conteneur peut avoir un endpoint par réseau :

```bash
docker network connect nourri_web pg-net
docker exec pg-net ip -o addr show       # eth0 ET eth1 : une adresse par réseau
```

Le branchement se fait **à chaud**, sans redémarrer le conteneur. `docker network disconnect` fait l'inverse.

Une fois l'étape validée : `docker rm -f pg-net`.
