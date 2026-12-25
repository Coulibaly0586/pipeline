---
title: Inspecter et comparer les images Nourri
points: 25
checks:
  - name: "nourri-nextjs:1.0.0 tourne avec l'utilisateur nextjs"
    run: |-
      docker image inspect nourri-nextjs:1.0.0 --format '{{.Config.User}}'
    expect:
      equals: "nextjs"
  - name: "nourri-strapi:1.0.0 tourne avec l'utilisateur node"
    run: |-
      docker image inspect nourri-strapi:1.0.0 --format '{{.Config.User}}'
    expect:
      equals: "node"
  - name: "L'ENTRYPOINT de Strapi passe par tini"
    run: |-
      docker image inspect nourri-strapi:1.0.0 --format '{{json .Config.Entrypoint}}'
    expect:
      contains: "tini"
hints:
  - "Dans `--format`, les champs s'écrivent `{{.Config.User}}`, `{{.Config.Entrypoint}}`, etc."
---

`docker image inspect` renvoie tout le JSON de l'image. Avec `--format`, on extrait seulement ce qui nous intéresse :

```bash
docker image inspect nourri-nextjs:1.0.0 --format 'User={{.Config.User}} Entrypoint={{.Config.Entrypoint}} Cmd={{.Config.Cmd}}'
docker image inspect nourri-strapi:1.0.0 --format 'User={{.Config.User}} Entrypoint={{.Config.Entrypoint}} Cmd={{.Config.Cmd}}'
docker image inspect nourri-nextjs:1.0.0 --format '{{.Os}}/{{.Architecture}} {{.Size}}'
```

Compare ensuite les historiques :

```bash
docker history nourri-nextjs:naive | head
docker history nourri-nextjs:1.0.0
docker history nourri-strapi:1.0.0
```

L'image naïve montre `npm install`, les sources et tout Debian. Les images multi-stage ne montrent que l'étape finale.
