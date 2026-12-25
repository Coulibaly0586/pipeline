---
title: Remplacer les valeurs en dur
points: 25
checks:
  - name: "Plus aucun mot de passe en dur dans docker-compose.yml"
    run: |-
      grep -cE '(PASSWORD|SECRET|SALT|APP_KEYS):[[:space:]]+[^$[:space:]]' docker-compose.yml
    expect:
      equals: "0"
  - name: "Compose remplace bien les variables (docker compose config)"
    run: |-
      docker compose config --format json | python3 -c "import json,sys; print(json.load(sys.stdin)['services']['postgres']['environment']['POSTGRES_PASSWORD'])"
    expect:
      matches: "^[0-9a-f]{32}$"
  - name: "Les images portent le nom du registre"
    run: |-
      docker compose config --images | sort | paste -sd' '
    expect:
      contains: "/nourri-nextjs:"
hints:
  - "La 1re vérification cherche une ligne PASSWORD, SECRET, SALT ou APP_KEYS dont la valeur ne commence pas par $."
  - "Le mot de passe attendu est celui que gen-env.sh a écrit dans .env : 32 caractères hexadécimaux."
---

Dans `~/nourri/docker-compose.yml`, remplace chaque valeur en dur par sa variable (version complète : `nourri-corrige/docker-compose.yml`) :

```yaml
  postgres:
    environment:
      POSTGRES_DB: ${POSTGRES_DB}
      POSTGRES_USER: ${POSTGRES_USER}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}

  strapi:
    image: ${REGISTRY}/nourri-strapi:${STRAPI_TAG}
    environment:
      DATABASE_HOST: postgres
      DATABASE_PORT: 5432
      DATABASE_NAME: ${POSTGRES_DB}
      DATABASE_USERNAME: ${POSTGRES_USER}
      DATABASE_PASSWORD: ${POSTGRES_PASSWORD}
      PUBLIC_URL: https://${STRAPI_DOMAIN}
      APP_KEYS: ${APP_KEYS}
      API_TOKEN_SALT: ${API_TOKEN_SALT}
      ADMIN_JWT_SECRET: ${ADMIN_JWT_SECRET}
      TRANSFER_TOKEN_SALT: ${TRANSFER_TOKEN_SALT}
      JWT_SECRET: ${JWT_SECRET}
      ENCRYPTION_KEY: ${ENCRYPTION_KEY}
    labels:
      - traefik.http.routers.strapi.rule=Host(`${STRAPI_DOMAIN}`)
      # … les autres labels ne changent pas

  nextjs:
    build:
      args:
        NEXT_PUBLIC_SITE_URL: https://${DOMAIN}
    image: ${REGISTRY}/nourri-nextjs:${NEXTJS_TAG}
    labels:
      - traefik.http.routers.nextjs.rule=Host(`${DOMAIN}`)
      # …
```

```bash
docker compose config | grep -A3 "POSTGRES_"      # les valeurs remplacées
```
