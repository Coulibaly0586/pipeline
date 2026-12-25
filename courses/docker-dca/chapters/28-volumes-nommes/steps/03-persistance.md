---
title: Prouver que les données survivent aux conteneurs
points: 25
checks:
  - name: "La table preuve existe toujours"
    run: |-
      docker exec postgres psql -U nourri -d nourri -tAc "select count(*) from preuve"
    expect:
      gt: 0
  - name: "Ces données sont PLUS ANCIENNES que le conteneur postgres actuel (il a été recréé)"
    run: |-
      row=$(docker exec postgres psql -U nourri -d nourri -tAc "select extract(epoch from min(cree))::bigint from preuve")
      created=$(date -d "$(docker inspect -f '{{.Created}}' postgres)" +%s)
      [ "$row" -lt "$created" ]
hints:
  - "La 2e vérification compare l'heure d'écriture de la donnée à l'heure de création du conteneur : il faut vraiment détruire puis recréer postgres."
  - "Recrée postgres avec exactement la même commande, en particulier le même -v postgres_data:…"
---

Écris une donnée horodatée dans la base :

```bash
docker exec postgres psql -U nourri -d nourri \
  -c "create table preuve (cree timestamptz default now()); insert into preuve default values;"
```

Pour aller plus loin, crée aussi ton compte dans l'admin (`http://IP_VM:1337/admin`) et ajoute une recette avec une **photo** : elle atterrira dans `strapi_uploads`.

**Détruis tout** :

```bash
docker rm -f strapi postgres
```

Puis recrée les deux conteneurs avec **les mêmes commandes** qu'à l'étape 2. La donnée est toujours là, plus ancienne que le conteneur qui la sert :

```bash
docker exec postgres psql -U nourri -d nourri -c "select cree from preuve;"
```
