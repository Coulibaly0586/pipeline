---
title: Lancer la stack en une commande
points: 50
checks:
  - name: "Les deux services tournent"
    run: |-
      docker compose ps --services --status running | sort | paste -sd' '
    expect:
      exit_code: 0
      equals: "postgres strapi"
  - name: "Compose a préfixé le volume : nourri_postgres_data"
    run: |-
      docker volume inspect -f '{{index .Labels "com.docker.compose.project"}}' nourri_postgres_data
    expect:
      equals: "nourri"
  - name: "Strapi répond sur le port 1337"
    run: |-
      curl -s http://localhost:1337/api/recettes
    expect:
      exit_code: 0
      contains: '"data"'
hints:
  - "Strapi met une trentaine de secondes à démarrer : docker compose logs -f strapi, puis Ctrl+C sur « Strapi started successfully »."
  - "Un conteneur du même nom existe déjà ? Les conteneurs de la stack manuelle doivent être supprimés (fin du chapitre 29)."
---

```bash
docker compose up -d
docker compose ps
docker network ls | grep nourri     # nourri_web, nourri_internal : préfixés
docker volume ls | grep nourri      # nourri_postgres_data
docker compose logs -f strapi       # Ctrl+C quand Strapi a démarré
curl http://localhost:1337/api/recettes
```

Compare la longueur de ce fichier avec les `docker run` du chapitre 28 😉

Une fois l'étape validée :

```bash
docker compose down        # supprime conteneurs et réseaux, garde le volume
```
