---
title: Écrire un premier Compose à deux services
points: 30
checks:
  - name: "docker-compose.yml est valide"
    run: |-
      docker compose config -q
  - name: "Il déclare les services postgres et strapi"
    run: |-
      docker compose config --services | sort | paste -sd' '
    expect:
      exit_code: 0
      contains: "postgres strapi"
hints:
  - "docker compose config affiche la ligne exacte de l'erreur : c'est presque toujours l'indentation."
  - "Lance les commandes depuis ~/nourri, le dossier qui contient docker-compose.yml."
---

Pour bien sentir la syntaxe, commence avec **2 services**. Dans `~/nourri/docker-compose.yml` :

```yaml
name: nourri

services:
  postgres:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: nourri
      POSTGRES_USER: nourri
      POSTGRES_PASSWORD: nourri
    volumes:
      - postgres_data:/var/lib/postgresql/data
    networks:
      - internal

  strapi:
    image: nourri-strapi:1.0.0
    environment:
      DATABASE_PASSWORD: nourri
      APP_KEYS: a,b,c,d
      API_TOKEN_SALT: s
      ADMIN_JWT_SECRET: s
      TRANSFER_TOKEN_SALT: s
      JWT_SECRET: s
      ENCRYPTION_KEY: s
    ports:
      - "1337:1337"
    networks:
      - web          # réseau normal : permet de publier le port
      - internal     # pour joindre postgres

networks:
  web:
  internal:

volumes:
  postgres_data:
```

```bash
cd ~/nourri
docker compose config          # valide et affiche le fichier final
```
