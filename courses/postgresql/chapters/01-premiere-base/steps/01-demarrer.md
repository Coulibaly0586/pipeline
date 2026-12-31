---
title: PostgreSQL 17 en conteneur
points: 40
checks:
  - name: "La base est en bonne santé (healthy)"
    run: |-
      docker inspect -f '{{.State.Health.Status}}' "$(docker compose ps -q db)"
    expect:
      equals: "healthy"
  - name: "C'est PostgreSQL 17, et la base memo existe"
    run: |-
      docker compose exec -T db psql -U admin -d memo -tAc "SELECT current_setting('server_version_num')::int / 10000"
    expect:
      equals: "17"
  - name: "Le port n'est publié que sur 127.0.0.1:5433"
    run: |-
      docker compose port db 5432
    expect:
      equals: "127.0.0.1:5433"
  - name: "Le mot de passe est dans .env, et .env est exclu de Git"
    run: |-
      grep -c '^POSTGRES_PASSWORD=.\{16,\}' .env; grep -cx '\.env' .gitignore
    expect:
      matches: '^1\n1$'
hints:
  - "openssl rand -hex 16 génère un mot de passe de 32 caractères."
  - "« unhealthy » ou « starting » ? docker compose logs db, puis attends quelques secondes : l'initialisation prend un moment."
---

Crée `~/memo-pg/compose.yaml`, la base de Mémo :

```yaml
services:
  db:
    image: postgres:17-alpine
    environment:
      POSTGRES_DB: memo
      POSTGRES_USER: admin
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:?définis POSTGRES_PASSWORD dans .env}
    volumes:
      - pg_data:/var/lib/postgresql/data
    ports:
      - "127.0.0.1:5433:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U admin -d memo"]
      interval: 5s
      retries: 10
    restart: unless-stopped

volumes:
  pg_data:
```

Génère les secrets dans `.env` (jamais dans Git), puis démarre :

```bash
cd ~/memo-pg
echo "POSTGRES_PASSWORD=$(openssl rand -hex 16)" > .env
printf '.env\nsauvegardes/\n' > .gitignore
docker compose up -d --wait
docker compose exec db psql -U admin -d memo -c "SELECT version();"
```
