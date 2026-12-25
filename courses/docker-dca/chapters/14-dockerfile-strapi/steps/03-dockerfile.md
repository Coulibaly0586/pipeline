---
title: Écrire le Dockerfile multi-stage de Strapi
points: 15
checks:
  - name: "Le Dockerfile contient 2 étapes (FROM)"
    run: |-
      grep -ciE '^FROM[[:space:]]' strapi/Dockerfile
    expect:
      gt: 1
  - name: "L'étape finale n'installe pas les outils de compilation (build-base)"
    run: |-
      test -f strapi/Dockerfile && awk '/^FROM/{n++} n>=2' strapi/Dockerfile | grep -c build-base
    expect:
      equals: "0"
  - name: "tini est utilisé comme init dans l'ENTRYPOINT"
    run: |-
      grep -E '^ENTRYPOINT' strapi/Dockerfile
    expect:
      contains: "tini"
hints:
  - "Les outils de compilation (`build-base`, `python3`…) vont dans l'étape `builder` uniquement."
  - "L'image `node` fournit déjà un utilisateur `node` (UID 1000) : pas besoin d'en créer un."
---

Crée **`~/nourri/strapi/Dockerfile`** :

```dockerfile
# syntax=docker/dockerfile:1

# ---------- Étape 1 : builder ----------------------------------
FROM node:22-alpine AS builder

# Outils de compilation pour les dépendances natives (node-gyp, sharp...)
# Ils NE seront PAS dans l'image finale.
RUN apk add --no-cache build-base gcc autoconf automake zlib-dev libpng-dev vips-dev python3 git

ENV NODE_ENV=production
WORKDIR /opt/app

# Cache des dépendances : manifestes d'abord
COPY package.json package-lock.json ./
RUN npm ci --include=dev && npm cache clean --force

# Code source puis compilation du panneau d'administration
COPY . .
RUN npm run build

# On retire les devDependencies avant de copier vers le runner
RUN npm prune --omit=dev

# ---------- Étape 2 : runner -----------------------------------
FROM node:22-alpine AS runner

# Uniquement les bibliothèques d'exécution (pas de compilateur)
RUN apk add --no-cache vips netcat-openbsd tini

ENV NODE_ENV=production \
    HOST=0.0.0.0 \
    PORT=1337

WORKDIR /opt/app

# Application compilée + node_modules de production uniquement
COPY --from=builder --chown=node:node /opt/app ./
COPY --chown=node:node --chmod=755 entrypoint.sh /usr/local/bin/entrypoint.sh

USER node
EXPOSE 1337

# tini = init minimal, puis entrypoint.sh, puis le CMD
ENTRYPOINT ["/sbin/tini", "--", "/usr/local/bin/entrypoint.sh"]
CMD ["npm", "run", "start"]
```

Note `npm ci --include=dev` : avec `NODE_ENV=production`, npm sauterait les devDependencies, or `strapi build` en a besoin. On les retire ensuite avec `npm prune`.
