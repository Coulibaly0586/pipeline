---
title: Relancer avec les nouveaux secrets
points: 30
checks:
  - name: "postgres utilise le mot de passe du .env"
    run: |-
      [ "$(docker inspect -f '{{range .Config.Env}}{{println .}}{{end}}' $(docker compose ps -q postgres) | grep '^POSTGRES_PASSWORD=')" = "$(grep '^POSTGRES_PASSWORD=' .env)" ]
  - name: "Strapi se connecte à la base avec ce mot de passe (API en HTTPS)"
    run: |-
      curl -sk --resolve strapi.nourri.localhost:443:127.0.0.1 https://strapi.nourri.localhost/api/recettes
    expect:
      exit_code: 0
      contains: '"data"'
hints:
  - "Strapi n'arrive pas à se connecter ? La base a été créée avec l'ancien mot de passe : docker compose down -v, puis up."
---

Le mot de passe de Postgres a changé : on repart d'une base vide.

```bash
docker compose down -v
docker compose up -d --build
docker compose exec strapi env | grep DATABASE_
docker inspect nourri-strapi-1 --format '{{json .Config.Env}}'   # 👀 les secrets sont visibles !
```

La dernière commande montre la limite des variables d'environnement : quiconque a accès au daemon lit les secrets. D'où les **secrets Docker** de la théorie, montés comme fichiers.

⚠️ **Laisse la stack tourner** pour le chapitre suivant.
