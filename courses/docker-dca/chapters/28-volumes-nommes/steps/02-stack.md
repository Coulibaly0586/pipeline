---
title: Lancer la stack avec ses volumes
points: 25
checks:
  - name: "postgres range ses données dans postgres_data"
    run: |-
      docker inspect -f '{{range .Mounts}}{{.Name}}:{{.Destination}} {{end}}' postgres
    expect:
      contains: "postgres_data:/var/lib/postgresql/data"
  - name: "strapi range ses envois dans strapi_uploads"
    run: |-
      docker inspect -f '{{range .Mounts}}{{.Name}}:{{.Destination}} {{end}}' strapi
    expect:
      contains: "strapi_uploads:/opt/app/public/uploads"
hints:
  - "Strapi est créé sur nourri_web (pour publier le port 1337), puis relié à nourri_internal : son entrypoint attend Postgres jusqu'à 60 s."
---

```bash
docker run -d --name postgres --network nourri_internal \
  -e POSTGRES_DB=nourri -e POSTGRES_USER=nourri -e POSTGRES_PASSWORD=nourri \
  -v postgres_data:/var/lib/postgresql/data \
  postgres:16-alpine

docker run -d --name strapi --network nourri_web -p 1337:1337 \
  -e APP_KEYS=a,b,c,d -e API_TOKEN_SALT=s -e ADMIN_JWT_SECRET=s \
  -e TRANSFER_TOKEN_SALT=s -e JWT_SECRET=s -e ENCRYPTION_KEY=s \
  -e DATABASE_PASSWORD=nourri \
  -v strapi_uploads:/opt/app/public/uploads \
  nourri-strapi:1.0.0
docker network connect nourri_internal strapi
docker logs -f strapi      # Ctrl+C sur « Strapi started successfully »
```
