---
title: Réordonner les instructions dans Dockerfile.cache
points: 30
checks:
  - name: "Le fichier nextjs/Dockerfile.cache existe"
    run: |-
      test -f nextjs/Dockerfile.cache
  - name: "package.json est copié AVANT le code source (COPY . .)"
    run: |-
      a=$(grep -nE '^COPY[[:space:]]+package' nextjs/Dockerfile.cache | head -n 1 | cut -d: -f1)
      b=$(grep -nE '^COPY[[:space:]]+\.[[:space:]]+\.' nextjs/Dockerfile.cache | head -n 1 | cut -d: -f1)
      [ -n "$a" ] && [ -n "$b" ] && [ "$a" -lt "$b" ]
  - name: "Les dépendances sont installées avec npm ci"
    run: |-
      grep -Eq '^RUN[[:space:]]+npm ci' nextjs/Dockerfile.cache
hints:
  - "Deux `COPY` : d'abord les manifestes (`package.json package-lock.json ./`), puis tout le reste (`. .`)."
  - "`npm ci` se place entre les deux `COPY`."
---

Crée **`~/nourri/nextjs/Dockerfile.cache`** en appliquant la règle d'or :

```dockerfile
FROM node:22
WORKDIR /app

# 1. Dépendances d'abord (change rarement)
COPY package.json package-lock.json ./
RUN npm ci

# 2. Code source ensuite (change souvent)
COPY . .
RUN npm run build

EXPOSE 3000
CMD ["npm", "start"]
```

Désormais, modifier `app/page.js` n'invalide que `COPY . .` et ce qui suit. `RUN npm ci` reste en cache tant que `package.json` et `package-lock.json` ne bougent pas.
