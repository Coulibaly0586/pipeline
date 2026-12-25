---
title: Explorer ce que tu vas conteneuriser
points: 20
checks:
  - name: "Next.js lit l'adresse de Strapi dans STRAPI_URL"
    run: |-
      grep -c "STRAPI_URL" nextjs/app/page.js
    expect:
      gt: 0
  - name: "Strapi lit l'hôte de la base dans DATABASE_HOST"
    run: |-
      grep -c "DATABASE_HOST" strapi/config/database.js
    expect:
      gt: 0
hints:
  - "grep -n STRAPI_URL nextjs/app/page.js montre la ligne exacte et sa valeur par défaut."
---

```bash
cd ~/nourri
tree -L 3 -I node_modules
```

```
nourri/
├── nextjs/                 ← frontend
│   ├── package.json        ← dépendances (next, react)
│   ├── package-lock.json   ← versions exactes (pour npm ci)
│   ├── next.config.mjs
│   └── app/page.js         ← la page : appelle STRAPI_URL/api/recettes
└── strapi/                 ← backend
    ├── package.json
    ├── config/database.js  ← lit DATABASE_HOST, DATABASE_PASSWORD…
    ├── config/server.js    ← lit APP_KEYS, PORT…
    └── src/api/recette/    ← le type de contenu « Recette »
```

À retenir dès maintenant, ça servira tout le long :

- Next.js lit **`STRAPI_URL`** (par défaut `http://strapi:1337`) ;
- Strapi lit **`DATABASE_HOST`** (par défaut `postgres`), `DATABASE_PASSWORD` et 6 secrets obligatoires (`APP_KEYS`, `API_TOKEN_SALT`, `ADMIN_JWT_SECRET`, `TRANSFER_TOKEN_SALT`, `JWT_SECRET`, `ENCRYPTION_KEY`) ;
- au premier démarrage, Strapi crée 3 recettes de démonstration (`src/index.js`).

```bash
grep -n "STRAPI_URL" nextjs/app/page.js
grep -n "DATABASE_HOST" strapi/config/database.js
```
