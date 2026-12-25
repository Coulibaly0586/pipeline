---
title: Passer un ARG au build et vérifier qu'il ne fuit pas
points: 25
checks:
  - name: "L'image nourri-nextjs:argtest existe"
    run: |-
      docker image inspect nourri-nextjs:argtest
  - name: "NEXT_PUBLIC_SITE_URL n'apparaît pas dans l'Env de l'image finale"
    run: |-
      docker image inspect nourri-nextjs:argtest --format '{{json .Config.Env}}'
    expect:
      exit_code: 0
      not_contains: "NEXT_PUBLIC_SITE_URL"
hints:
  - "L'ARG est déclaré dans l'étape `builder` du Dockerfile du chapitre 13."
---

Le Dockerfile de Next.js (chapitre 13) déclare `ARG NEXT_PUBLIC_SITE_URL` dans l'étape `builder`. Passe-lui une valeur au build :

```bash
cd ~/nourri/nextjs
docker build --build-arg NEXT_PUBLIC_SITE_URL=https://nourri.exemple.fr -t nourri-nextjs:argtest .
docker image inspect nourri-nextjs:argtest --format '{{json .Config.Env}}'
```

`NEXT_PUBLIC_SITE_URL` **n'apparaît pas** : la variable vivait dans l'étape `builder`, et l'étape finale ne l'a pas. ARG + étape jetée = rien ne fuit. La valeur a pourtant bien été utilisée : elle est gravée dans le JavaScript compilé.
