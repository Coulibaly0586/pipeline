---
title: Écrire le .dockerignore de Strapi
points: 10
checks:
  - name: "Les fichiers .env sont exclus"
    run: |-
      grep -qxF '.env*' strapi/.dockerignore
  - name: "Les fichiers uploadés sont exclus"
    run: |-
      grep -qxF 'public/uploads/*' strapi/.dockerignore
hints:
  - "Le `!` en début de ligne réautorise un fichier : ici on garde seulement le `.gitkeep` du dossier uploads."
---

Crée **`~/nourri/strapi/.dockerignore`** :

```
node_modules
build
dist
.cache
.tmp
.strapi
npm-debug.log*
.env*
public/uploads/*
!public/uploads/.gitkeep
Dockerfile*
.dockerignore
.git
README.md
```

On n'embarque **jamais** les fichiers uploadés par les utilisateurs ni le `.env` dans l'image : ce sont des données et des secrets, pas du code.
