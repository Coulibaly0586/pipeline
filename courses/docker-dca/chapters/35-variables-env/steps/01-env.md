---
title: Documenter et générer le .env
points: 25
checks:
  - name: ".env.example documente les variables (avec des valeurs factices)"
    run: |-
      grep -c '^POSTGRES_PASSWORD=changeme$' .env.example
    expect:
      equals: "1"
  - name: ".env existe et ne contient plus aucune valeur factice"
    run: |-
      test -f .env && grep -c changeme .env
    expect:
      equals: "0"
  - name: ".env est ignoré par Git"
    run: |-
      grep -qxE '/?\.env' .gitignore
hints:
  - "gen-env.sh ne fait rien si .env existe déjà : supprime-le pour le régénérer."
---

`~/nourri/.env.example` (versionné) :

```bash
# ===== Stack Nourri - variables d'environnement =====
# Copier en .env (ou lancer ./scripts/gen-env.sh). NE JAMAIS COMMITER .env

# --- Domaines ---
DOMAIN=nourri.localhost
STRAPI_DOMAIN=strapi.nourri.localhost

# --- Versions des images ---
REGISTRY=localhost:5000
NEXTJS_TAG=1.0.0
STRAPI_TAG=1.0.0

# --- PostgreSQL ---
POSTGRES_DB=nourri
POSTGRES_USER=nourri
POSTGRES_PASSWORD=changeme

# --- Strapi : secrets (générer avec : openssl rand -base64 24) ---
APP_KEYS=cle1,cle2,cle3,cle4
API_TOKEN_SALT=changeme
ADMIN_JWT_SECRET=changeme
TRANSFER_TOKEN_SALT=changeme
JWT_SECRET=changeme
ENCRYPTION_KEY=changeme
```

(Mets `REGISTRY=registry.nourri.local:5000` si tu as fait le chapitre 21.)

`~/nourri/scripts/gen-env.sh` génère un vrai `.env` avec des secrets aléatoires :

```sh
#!/bin/sh
# Crée .env à partir de .env.example avec des secrets aléatoires
set -e
cd "$(dirname "$0")/.."
[ -f .env ] && { echo ".env existe déjà, rien à faire"; exit 0; }
rnd() { openssl rand -base64 24 | tr -d '\n'; }
sed \
  -e "s|^APP_KEYS=.*|APP_KEYS=$(rnd),$(rnd),$(rnd),$(rnd)|" \
  -e "s|^API_TOKEN_SALT=.*|API_TOKEN_SALT=$(rnd)|" \
  -e "s|^ADMIN_JWT_SECRET=.*|ADMIN_JWT_SECRET=$(rnd)|" \
  -e "s|^TRANSFER_TOKEN_SALT=.*|TRANSFER_TOKEN_SALT=$(rnd)|" \
  -e "s|^JWT_SECRET=.*|JWT_SECRET=$(rnd)|" \
  -e "s|^ENCRYPTION_KEY=.*|ENCRYPTION_KEY=$(rnd)|" \
  -e "s|^POSTGRES_PASSWORD=.*|POSTGRES_PASSWORD=$(openssl rand -hex 16)|" \
  .env.example > .env
echo ".env généré"
```

```bash
chmod +x scripts/gen-env.sh && ./scripts/gen-env.sh
```

`~/nourri/.gitignore` :

```
.env
node_modules/
.next/
traefik/certs/*
!traefik/certs/.gitkeep
```
