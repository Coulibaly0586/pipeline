---
title: Ajouter le healthcheck de Postgres
points: 40
checks:
  - name: "Le healthcheck de postgres utilise pg_isready"
    run: |-
      docker inspect -f '{{json .Config.Healthcheck.Test}}' $(docker compose ps -q postgres)
    expect:
      contains: "pg_isready"
  - name: "postgres est healthy"
    run: |-
      docker inspect -f '{{.State.Health.Status}}' $(docker compose ps -q postgres)
    expect:
      equals: "healthy"
hints:
  - "Le healthcheck se met sous le service postgres, au même niveau que environment."
  - "Juste après le lancement, l'état est « starting » : attends quelques secondes."
---

Dans `~/nourri/docker-compose.yml`, ajoute au service `postgres` :

```yaml
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U $${POSTGRES_USER} -d $${POSTGRES_DB}"]
      interval: 5s
      timeout: 3s
      retries: 10
      start_period: 10s
```

```bash
docker compose up -d        # ne recrée que postgres : sa définition a changé
docker compose ps           # (health: starting) puis (healthy)
docker inspect nourri-postgres-1 --format '{{json .State.Health}}' | python3 -m json.tool
```
