---
title: Construire l'image et comparer les tailles
points: 20
checks:
  - name: "L'image nourri-nextjs:1.0.0 existe"
    run: |-
      docker image inspect nourri-nextjs:1.0.0
    expect:
      exit_code: 0
  - name: "L'image fait moins de 450 Mo (la version naïve dépasse 1 Go)"
    run: |-
      docker image inspect nourri-nextjs:1.0.0 --format '{{.Size}}'
    expect:
      lt: 450000000
  - name: "L'historique de l'image ne contient plus « npm ci »"
    run: |-
      docker history --no-trunc --format '{{.CreatedBy}}' nourri-nextjs:1.0.0
    expect:
      exit_code: 0
      not_contains: "npm ci"
hints:
  - "Lance le build depuis `~/nourri/nextjs` : `docker build -t nourri-nextjs:1.0.0 .`"
  - "Si l'image dépasse 450 Mo, vérifie que l'étape finale part bien de `node:22-alpine` et ne copie pas tout `/app`."
---

```bash
cd ~/nourri/nextjs
docker build -t nourri-nextjs:1.0.0 .
docker images nourri-nextjs
```

Tu dois obtenir quelque chose comme (avec l'ancien stockage overlay2) :

```
REPOSITORY      TAG     SIZE
nourri-nextjs   1.0.0   ~200 Mo   ← multi-stage
nourri-nextjs   cache   ~1,3 Go
nourri-nextjs   naive   ~1,3 Go
```

> Avec le **stockage containerd** (le défaut des installations récentes de Docker 29), `docker images` affiche environ **300 Mo** pour la même image : la taille compte à la fois les layers compressés et décompressés. Ce qui compte, c'est l'écart avec la version naïve, qui dépasse largement 1 Go.

Regarde maintenant l'historique : les étapes `deps` et `builder` ont **disparu**. Il ne reste aucune trace de `npm ci` ni du code source.

```bash
docker history nourri-nextjs:1.0.0
```
