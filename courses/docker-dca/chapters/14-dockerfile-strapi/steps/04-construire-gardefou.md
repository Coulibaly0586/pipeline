---
title: Construire l'image et tester le garde-fou
points: 15
checks:
  - name: "L'image nourri-strapi:1.0.0 existe"
    run: |-
      docker image inspect nourri-strapi:1.0.0
  - name: "Sans secrets, l'entrypoint refuse de démarrer"
    run: |-
      docker run --rm nourri-strapi:1.0.0 2>&1
    expect:
      contains: "la variable APP_KEYS"
hints:
  - "Le build compile l'admin React : compte plusieurs minutes la première fois."
---

```bash
cd ~/nourri/strapi
docker build -t nourri-strapi:1.0.0 .
```

Pour comparer, construis aussi une version naïve. Crée `Dockerfile.naive` :

```dockerfile
FROM node:22
WORKDIR /opt/app
COPY . .
RUN npm install
RUN npm run build
EXPOSE 1337
CMD ["npm", "run", "start"]
```

```bash
docker build -f Dockerfile.naive -t nourri-strapi:naive .
docker images nourri-strapi
```

Lance maintenant l'image **sans aucune variable** :

```bash
docker run --rm nourri-strapi:1.0.0
# [entrypoint] ERREUR : la variable APP_KEYS n'est pas définie
```

Le garde-fou fonctionne : un conteneur mal configuré s'arrête tout de suite avec un message clair, au lieu de planter plus loin.
