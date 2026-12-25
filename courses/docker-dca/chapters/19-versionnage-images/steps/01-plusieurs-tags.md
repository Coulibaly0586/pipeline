---
title: Donner plusieurs tags à une même image
points: 30
checks:
  - name: "nourri-nextjs:1.0 est la même image que 1.0.0"
    run: |-
      [ "$(docker image inspect -f '{{.Id}}' localhost:5000/nourri-nextjs:1.0.0)" = "$(docker image inspect -f '{{.Id}}' localhost:5000/nourri-nextjs:1.0)" ]
  - name: "nourri-nextjs:latest est la même image que 1.0.0"
    run: |-
      [ "$(docker image inspect -f '{{.Id}}' localhost:5000/nourri-nextjs:1.0.0)" = "$(docker image inspect -f '{{.Id}}' localhost:5000/nourri-nextjs:latest)" ]
  - name: "Strapi est tagué avec sa variante (1.0.0-alpine)"
    run: |-
      docker image inspect localhost:5000/nourri-strapi:1.0.0-alpine
  - name: "PostgreSQL a sa copie maîtrisée (nourri-postgres:16)"
    run: |-
      docker image inspect localhost:5000/nourri-postgres:16
hints:
  - "docker tag ne copie rien : vérifie avec docker images que les tags d'une même image partagent l'IMAGE ID."
---

```bash
REG=localhost:5000

# Next.js : trois niveaux de suivi
docker tag nourri-nextjs:1.0.0 $REG/nourri-nextjs:1.0.0
docker tag nourri-nextjs:1.0.0 $REG/nourri-nextjs:1.0
docker tag nourri-nextjs:1.0.0 $REG/nourri-nextjs:latest

# Strapi : version + variante
docker tag nourri-strapi:1.0.0 $REG/nourri-strapi:1.0.0-alpine

# PostgreSQL : une copie maîtrisée dans NOTRE registre
docker tag postgres:16-alpine $REG/nourri-postgres:16

docker images | grep $REG      # même IMAGE ID pour les tags d'une même image
```

Pourquoi recopier `postgres` chez soi ? Si l'image officielle change ou disparaît, la production ne dépend plus de Docker Hub.
