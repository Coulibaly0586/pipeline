## La démarche

Une instance 18 neuve à côté de la 17, les rôles avant la base, puis des vérifications qui reprennent tout ce qui a été mis en place depuis le début du cours. L'instance 17 reste intacte : c'est le retour arrière.

## Le service db18

```yaml
  db18:
    image: postgres:18-alpine
    environment:
      POSTGRES_DB: memo
      POSTGRES_USER: admin
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:?définis POSTGRES_PASSWORD dans .env}
    command: postgres -c shared_preload_libraries=pg_stat_statements
    volumes:
      - pg_data18:/var/lib/postgresql          # le nouvel emplacement de l'image 18
    ports:
      - "127.0.0.1:5434:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U admin -d memo"]
      interval: 5s
      retries: 10
```

## La migration

```bash
docker compose up -d --wait db18
# 1. Les rôles (l'erreur sur admin, déjà créé, est attendue)
docker compose exec -T db pg_dumpall -U admin --globals-only | docker compose exec -T db18 psql -U admin -d postgres
# 2. La base, par un tuyau, sans fichier intermédiaire
docker compose exec -T db pg_dump -U admin -Fc memo | docker compose exec -T db18 pg_restore -U admin -d memo --no-owner --role=admin
# 3. Les statistiques (le dump ne les contient pas en 17)
docker compose exec -T db18 psql -U admin -d memo -c "ANALYZE;"
```

## Les erreurs fréquentes

- **Le volume monté sur `/var/lib/postgresql/data`** avec l'image 18 : le conteneur refuse de démarrer. Ses journaux (`docker compose logs db18`) donnent la solution : un seul montage, sur `/var/lib/postgresql`.
- **La base avant les rôles** : chaque `GRANT … TO memo_app` échoue, et l'application ne peut plus se connecter après la bascule.
- **Oublier `ANALYZE`** après la restauration : sans statistiques, PostgreSQL choisit mal ses plans, et la nouvelle version paraît plus lente que l'ancienne.
- **Supprimer l'instance 17 tout de suite** : plus de retour arrière possible si un problème apparaît le lendemain.
