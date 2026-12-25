---
title: Faire tourner Next.js, Strapi et PostgreSQL ensemble
points: 20
checks:
  - name: "L'API de Strapi renvoie les recettes"
    run: |-
      curl -s http://localhost:1337/api/recettes
    expect:
      contains: '"data"'
  - name: "Next.js affiche les recettes (plus de « Strapi injoignable »)"
    run: |-
      curl -s http://localhost:3000
    expect:
      exit_code: 0
      not_contains: "Strapi injoignable"
hints:
  - "Les 3 conteneurs doivent être sur le même réseau `nourri-test` pour se trouver par leur nom."
  - "`docker logs -f strapi` montre où en est le démarrage."
---

Un aperçu du réseau Docker (détaillé aux chapitres 22 à 25). Crée un réseau, puis lance Postgres et Strapi dessus :

```bash
docker network create nourri-test

docker run -d --name postgres --network nourri-test \
  -e POSTGRES_DB=nourri -e POSTGRES_USER=nourri -e POSTGRES_PASSWORD=nourri \
  postgres:16-alpine

docker run -d --name strapi --network nourri-test -p 1337:1337 \
  -e APP_KEYS=a,b,c,d -e API_TOKEN_SALT=s -e ADMIN_JWT_SECRET=s \
  -e TRANSFER_TOKEN_SALT=s -e JWT_SECRET=s -e ENCRYPTION_KEY=s \
  -e DATABASE_PASSWORD=nourri \
  nourri-strapi:1.0.0

docker logs -f strapi              # attend Postgres, puis "Strapi started successfully"
curl http://localhost:1337/api/recettes     # 3 recettes en JSON 🎉
```

L'admin est sur `http://IP_VM:1337/admin` (crée ton compte). Branche maintenant le frontend :

```bash
docker run -d --name nextjs --network nourri-test -p 3000:3000 nourri-nextjs:1.0.0
```

`http://IP_VM:3000` : **les recettes s'affichent** ! Next.js a trouvé `http://strapi:1337` grâce au DNS de Docker.

Une fois l'étape validée, fais le ménage :

```bash
docker rm -f nextjs strapi postgres && docker network rm nourri-test
```

✔️ **Bilan** : les 2 images Nourri fonctionnent ensemble. Compare avec `nourri-corrige/strapi/`.
