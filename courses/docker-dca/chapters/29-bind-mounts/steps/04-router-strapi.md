---
title: Faire passer Strapi par Traefik
points: 30
checks:
  - name: "Strapi répond en HTTPS via Traefik (strapi.nourri.localhost)"
    run: |-
      curl -sk --resolve strapi.nourri.localhost:443:127.0.0.1 https://strapi.nourri.localhost/api/recettes
    expect:
      exit_code: 0
      contains: '"data"'
  - name: "Strapi ne publie plus aucun port lui-même"
    run: |-
      docker port strapi | wc -l
    expect:
      equals: "0"
hints:
  - "Traefik lit les labels au démarrage du conteneur : il faut recréer Strapi pour les ajouter."
  - "--resolve force le nom vers 127.0.0.1 sans toucher à /etc/hosts ; -k accepte le certificat auto-signé."
---

Traefik lit les **labels** des conteneurs. On recrée Strapi **sans `-p`** (le volume garde les données !) :

```bash
docker rm -f strapi
docker run -d --name strapi --network nourri_internal \
  -e APP_KEYS=a,b,c,d -e API_TOKEN_SALT=s -e ADMIN_JWT_SECRET=s \
  -e TRANSFER_TOKEN_SALT=s -e JWT_SECRET=s -e ENCRYPTION_KEY=s \
  -e DATABASE_PASSWORD=nourri -e PUBLIC_URL=https://strapi.nourri.localhost \
  -v strapi_uploads:/opt/app/public/uploads \
  -l traefik.enable=true \
  -l 'traefik.http.routers.strapi.rule=Host(`strapi.nourri.localhost`)' \
  -l traefik.http.routers.strapi.entrypoints=websecure \
  -l traefik.http.routers.strapi.tls=true \
  -l traefik.http.services.strapi.loadbalancer.server.port=1337 \
  nourri-strapi:1.0.0
docker network connect nourri_web strapi

curl -k --resolve strapi.nourri.localhost:443:127.0.0.1 https://strapi.nourri.localhost/api/recettes
```

Le tableau de bord de Traefik (`http://IP_VM:8080`) montre le routeur `strapi`.

### Fin de la stack manuelle

Une fois l'étape validée :

```bash
docker rm -f traefik strapi postgres
docker network rm nourri_web nourri_internal
```

Les **volumes** `postgres_data` et `strapi_uploads` restent : on apprend à les nettoyer au chapitre suivant.
