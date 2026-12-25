---
title: Construire et mesurer le gain
points: 25
checks:
  - name: "L'image nourri-nextjs:cache existe"
    run: |-
      docker image inspect nourri-nextjs:cache
  - name: "L'image a bien été construite avec npm ci"
    run: |-
      docker history --no-trunc --format '{{.CreatedBy}}' nourri-nextjs:cache
    expect:
      contains: "npm ci"
hints:
  - "Cherche le mot `CACHED` dans la sortie du 2e build, sur la ligne de `RUN npm ci`."
---

```bash
cd ~/nourri/nextjs
time docker build -f Dockerfile.cache -t nourri-nextjs:cache .      # 1er build
echo "// modif 2" >> app/page.js
time docker build -f Dockerfile.cache -t nourri-nextjs:cache .      # "RUN npm ci" → CACHED ⚡
```

Compare les deux temps du 2e build (naïf contre cache). Puis change une version dans `package.json` et reconstruis : là, `npm ci` est **logiquement refait**, car les dépendances ont changé.

```bash
docker images nourri-nextjs
```

⚠️ L'image fait **toujours ~1,3 Go** : le cache accélère le build, il ne réduit pas la taille. C'est l'objet du chapitre suivant.
