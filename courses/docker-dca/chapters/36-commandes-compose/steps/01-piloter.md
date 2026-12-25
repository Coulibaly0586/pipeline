---
title: Piloter la stack, et survivre à un down
points: 40
checks:
  - name: "La table preuve_compose existe toujours"
    run: |-
      docker compose exec -T postgres sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -tAc "select count(*) from preuve_compose"'
    expect:
      gt: 0
  - name: "Cette donnée est PLUS ANCIENNE que le conteneur postgres actuel (down puis up)"
    run: |-
      row=$(docker compose exec -T postgres sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -tAc "select extract(epoch from min(cree))::bigint from preuve_compose"')
      created=$(date -d "$(docker inspect -f '{{.Created}}' $(docker compose ps -q postgres))" +%s)
      [ "$row" -lt "$created" ]
hints:
  - "docker compose stop puis start ne recrée pas les conteneurs : il faut un down, puis un up."
  - "Surtout pas de -v au down : il supprimerait la donnée."
---

Les commandes du quotidien :

```bash
cd ~/nourri
docker compose ps
docker compose logs --tail 20 traefik
docker compose logs -f strapi                 # Ctrl+C
docker compose top
docker compose exec nextjs wget -qO- http://strapi:1337/api/recettes | head -c 150
docker compose run --rm nextjs -e "console.log('tâche ponctuelle')"   # nouveau conteneur, supprimé après
```

Écris une donnée horodatée, avec `exec` :

```bash
docker compose exec postgres sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "create table preuve_compose (cree timestamptz default now()); insert into preuve_compose default values;"'
```

Puis **supprime tous les conteneurs**, sans `-v`, et relance :

```bash
docker compose down          # conteneurs et réseaux supprimés, volumes gardés
docker compose up -d
curl -sk https://nourri.localhost | grep -c "<h2>"     # les recettes sont toujours là
```
