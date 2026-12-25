---
title: Lire l'historique de l'image naïve
points: 10
checks:
  - name: "L'image nourri-nextjs:naive a plus de 3 layers"
    run: |-
      docker image inspect nourri-nextjs:naive --format '{{len .RootFS.Layers}}'
    expect:
      gt: 3
hints:
  - "L'image vient du chapitre 10. Si elle n'existe plus, reconstruis-la avec `Dockerfile.naive`."
---

```bash
docker history nourri-nextjs:naive
docker image inspect nourri-nextjs:naive --format '{{len .RootFS.Layers}} layers'
```

Dans l'historique, repère :

- le layer de `RUN npm install` : des centaines de Mo, devDependencies comprises ;
- le layer de `COPY . .` : tes sources ;
- les layers de `node:22` tout en bas : environ 1 Go à eux seuls (Debian complet et outils de compilation).

Les lignes à **0 B** (`CMD`, `EXPOSE`, `WORKDIR`…) ne sont que des métadonnées.
