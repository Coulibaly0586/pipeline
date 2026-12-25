## Démarré n'est pas prêt

`depends_on: [postgres]` attend que le conteneur Postgres **démarre**, **pas qu'il soit prêt**. Or Postgres met quelques secondes à initialiser sa base, surtout au premier lancement. Strapi se connecte trop tôt, plante, redémarre : **la boucle de redémarrages**.

```
 t=0s   conteneur postgres « running »          ← depends_on simple est satisfait ici
 t=4s   « ready to accept connections »         ← c'est ICI qu'il faudrait lancer Strapi
```

## La solution : healthcheck + condition

1. Un **healthcheck** sur Postgres : une commande lancée régulièrement **dans** le conteneur. Code de sortie `0` = healthy. **`pg_isready`** vérifie que Postgres accepte vraiment des connexions.
2. Sur Strapi, **`condition: service_healthy`** : Compose attend que le healthcheck soit positif.

```yaml
  postgres:
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U $${POSTGRES_USER} -d $${POSTGRES_DB}"]
      interval: 5s        # toutes les 5 s
      timeout: 3s         # échec si plus de 3 s
      retries: 10         # unhealthy après 10 échecs
      start_period: 10s   # délai de grâce au démarrage

  strapi:
    depends_on:
      postgres:
        condition: service_healthy
```

> `$$` échappe le `$` pour Compose : la variable est évaluée **dans le conteneur**, pas par Compose.

## Les 3 conditions

| Condition | Attend que… |
|---|---|
| `service_started` | le conteneur soit démarré (le depends_on simple) |
| `service_healthy` | le healthcheck soit **healthy** |
| `service_completed_successfully` | le conteneur se termine avec le code 0 (migration, initialisation) |

## Les états de santé

`starting` → `healthy` ou `unhealthy`, visibles dans `docker ps` et `docker inspect`.

> ⚠️ Hors Swarm, Docker **ne redémarre pas** un conteneur unhealthy : l'état de santé est une **information**, utilisée par depends_on, Traefik ou ta supervision.

Le healthcheck peut aussi s'écrire dans le Dockerfile (`HEALTHCHECK CMD …`). L'`entrypoint.sh` de Strapi (chapitre 14), qui attend le port 5432, reste une **deuxième ceinture de sécurité**.
