---
title: Alléger le contexte avec .dockerignore
points: 15
checks:
  - name: "node_modules est exclu du contexte"
    run: |-
      grep -qx 'node_modules' nextjs/.dockerignore
  - name: "Les fichiers .env sont exclus (pas de secrets dans l'image)"
    run: |-
      grep -qxF '.env*' nextjs/.dockerignore
hints:
  - "Une règle par ligne, sans espace autour."
---

Sans `.dockerignore`, `COPY . .` embarque tout : ton `node_modules` local (compilé pour ton OS, pas forcément celui de l'image), le dossier `.git`, et surtout d'éventuels fichiers `.env` avec des secrets.

Crée **`~/nourri/nextjs/.dockerignore`** :

```
node_modules
.next
npm-debug.log*
.env*
Dockerfile*
.dockerignore
.git
README.md
```

> On veut que les `node_modules` soient installés **dans** l'image, pour le bon OS et la bonne architecture.
