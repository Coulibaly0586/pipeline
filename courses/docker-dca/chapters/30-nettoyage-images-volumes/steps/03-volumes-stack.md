---
title: Repartir propre avant Compose
points: 30
checks:
  - name: "Les volumes de la stack manuelle ont été supprimés"
    run: |-
      docker volume ls -q | grep -cxE 'postgres_data|strapi_uploads'
    expect:
      equals: "0"
  - name: "Les images de production sont toujours là"
    run: |-
      docker image inspect nourri-nextjs:1.0.0 nourri-strapi:1.0.0 postgres:16-alpine > /dev/null
hints:
  - "Un volume utilisé par un conteneur (même arrêté) ne peut pas être supprimé : vérifie docker ps -a."
---

Compose créera ses propres volumes. On supprime donc ceux de la stack manuelle, **volontairement** et **par leur nom** :

```bash
docker volume rm postgres_data strapi_uploads
```

(⚠️ la donnée de preuve et l'éventuelle recette de test disparaissent : c'est voulu.)

Garde : `nourri-nextjs:1.0.0`, `nourri-strapi:1.0.0`, `postgres:16-alpine`, `traefik:v3.8` et ton registre.
