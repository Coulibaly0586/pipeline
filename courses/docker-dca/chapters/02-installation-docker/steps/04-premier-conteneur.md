---
title: Premier conteneur et première image de Nourri
points: 20
checks:
  - name: "hello-world s'exécute"
    run: |-
      docker run --rm hello-world
    expect:
      contains: "Hello from Docker!"
  - name: "L'image postgres:16-alpine est téléchargée"
    run: |-
      docker image inspect postgres:16-alpine
hints:
  - "Si le pull échoue, vérifie l'accès Internet de la VM (proxy, DNS) avec curl -I https://registry-1.docker.io."
---

```bash
docker run hello-world
```

Lis bien le message affiché : il décrit le trajet complet **CLI → daemon → téléchargement de l'image → création du conteneur**. C'est exactement l'architecture vue au chapitre 00.

Télécharge maintenant la première image de la stack Nourri, la base de données :

```bash
docker pull postgres:16-alpine
docker images
```

✔️ **Bilan** : Docker est installé depuis le dépôt officiel, utilisable sans sudo, et Postgres est prêt à servir.
