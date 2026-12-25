---
title: Strapi sur les deux réseaux
points: 25
checks:
  - name: "strapi est connecté à nourri_internal ET nourri_web"
    run: |-
      docker inspect -f '{{range $k, $v := .NetworkSettings.Networks}}{{$k}}{{"\n"}}{{end}}' strapi | sort | tr '\n' ' '
    expect:
      equals: "nourri_internal nourri_web"
  - name: "strapi tourne"
    run: |-
      docker inspect -f '{{.State.Running}}' strapi
    expect:
      equals: "true"
hints:
  - "nourri_internal est --internal : Strapi n'a accès à Internet que grâce à nourri_web."
---

Strapi a besoin de Postgres (réseau interne) et doit être joignable par Traefik plus tard (réseau web) :

```bash
docker run -d --name strapi --network nourri_internal \
  -e APP_KEYS=a,b,c,d -e API_TOKEN_SALT=s -e ADMIN_JWT_SECRET=s \
  -e TRANSFER_TOKEN_SALT=s -e JWT_SECRET=s -e ENCRYPTION_KEY=s \
  -e DATABASE_PASSWORD=nourri \
  nourri-strapi:1.0.0
docker network connect nourri_web strapi
docker logs -f strapi      # attends « Strapi started successfully »
```
