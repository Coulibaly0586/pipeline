---
title: Faire attendre Strapi
points: 40
checks:
  - name: "strapi attend que postgres soit healthy"
    run: |-
      docker inspect -f '{{index .Config.Labels "com.docker.compose.depends_on"}}' $(docker compose ps -q strapi)
    expect:
      contains: "postgres:service_healthy"
  - name: "Repartie de zéro, la stack démarre sans que Strapi redémarre"
    run: |-
      docker inspect -f '{{.RestartCount}}' $(docker compose ps -q strapi)
    expect:
      equals: "0"
  - name: "Strapi a démarré APRÈS que postgres a été prêt"
    run: |-
      ready=$(docker compose logs -t --no-log-prefix postgres 2>&1 | grep 'ready to accept connections' | tail -n 1 | cut -d' ' -f1)
      started=$(docker inspect -f '{{.State.StartedAt}}' $(docker compose ps -q strapi))
      [ -n "$ready" ] && [ "$(date -d "$started" +%s%N)" -ge "$(date -d "$ready" +%s%N)" ]
hints:
  - "Les vérifications demandent de repartir de zéro : docker compose down -v, puis up -d."
  - "La dernière compare l'heure de démarrage de Strapi à la ligne « ready to accept connections » des logs de Postgres."
---

Remplace le `depends_on` de `strapi` :

```yaml
    depends_on:
      postgres:
        condition: service_healthy
```

Teste **depuis zéro** (base vide = le cas le plus lent) :

```bash
docker compose down -v          # ⚠️ -v supprime les volumes : base remise à zéro
docker compose up -d            # observe : postgres Healthy, PUIS strapi Started
docker compose ps
docker compose logs -t postgres | grep "ready to accept"    # l'heure où Postgres est prêt
docker inspect -f '{{.State.StartedAt}}' nourri-strapi-1     # Strapi a démarré après
```

### Pour comparer

Remets temporairement `depends_on: [postgres]`, refais `docker compose down -v && docker compose up -d`, puis `docker compose logs strapi` : c'est l'entrypoint qui « sauve » Strapi en attendant le port 5432. Remets ensuite `condition: service_healthy`.

⚠️ **Laisse la stack tourner** pour le chapitre suivant.
