---
title: "Le contre-exemple : le volume anonyme orphelin"
points: 15
checks:
  - name: "Un volume anonyme orphelin est apparu"
    run: |-
      docker volume ls -qf dangling=true | grep -cE '^[0-9a-f]{64}$'
    expect:
      gt: 0
hints:
  - "Un volume anonyme se reconnaît à son nom : 64 caractères hexadécimaux."
---

Lance un Postgres **sans** `-v`, puis supprime-le :

```bash
docker run -d --name pg-ephemere -e POSTGRES_PASSWORD=x postgres:16-alpine
docker rm -f pg-ephemere
docker volume ls          # un volume au nom aléatoire est resté
```

L'image déclare `VOLUME /var/lib/postgresql/data` : Docker a créé un volume anonyme… que personne ne réutilisera jamais. Sur un serveur, ils s'accumulent par dizaines. On les nettoiera au chapitre 30.

⚠️ **Laisse `postgres` et `strapi` tourner** pour le chapitre suivant.
