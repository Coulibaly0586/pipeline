---
title: Le schéma de Mémo
points: 40
checks:
  - name: "La table notes a ses trois colonnes, avec les bons types"
    run: |-
      docker compose exec -T db psql -U admin -d memo -tAc "SELECT string_agg(column_name || ':' || data_type, ',' ORDER BY ordinal_position) FROM information_schema.columns WHERE table_name = 'notes'"
    expect:
      equals: "id:bigint,texte:text,cree_le:timestamp with time zone"
  - name: "Au moins 1 000 notes"
    run: |-
      docker compose exec -T db psql -U admin -d memo -tAc "SELECT count(*) FROM notes"
    expect:
      gt: 999
  - name: "La base refuse une note vide et une note sans texte"
    run: |-
      a=$(docker compose exec -T db psql -U admin -d memo -tAc "INSERT INTO notes (texte) VALUES ('')" 2>&1 | grep -c ERROR); b=$(docker compose exec -T db psql -U admin -d memo -tAc "INSERT INTO notes (cree_le) VALUES (now())" 2>&1 | grep -c ERROR); echo "$a $b"
    expect:
      equals: "1 1"
  - name: "Le schéma est versionné dans schema.sql"
    run: |-
      grep -ciE 'create table (if not exists )?notes' schema.sql
    expect:
      equals: "1"
hints:
  - "docker compose exec -T db psql -U admin -d memo < schema.sql : -T, parce que l'entrée vient d'un fichier."
  - "generate_series(1, 1000) produit 1 000 lignes : INSERT INTO notes (texte) SELECT 'note ' || n FROM generate_series(1, 1000) AS n;"
---

Écris `~/memo-pg/schema.sql`, le schéma de la théorie (une table `notes` : `id` en identité, `texte` obligatoire de 1 à 500 caractères, `cree_le` avec fuseau et valeur par défaut), suivi de **1 000 notes** de démonstration. Charge-le depuis le fichier :

```bash
cd ~/memo-pg
docker compose exec -T db psql -U admin -d memo -v ON_ERROR_STOP=1 < schema.sql
docker compose exec db psql -U admin -d memo -c '\d notes'
docker compose exec db psql -U admin -d memo -c "SELECT count(*), min(cree_le), max(cree_le) FROM notes;"
```

`-v ON_ERROR_STOP=1` : psql s'arrête à la première erreur au lieu de continuer avec un schéma à moitié créé.
