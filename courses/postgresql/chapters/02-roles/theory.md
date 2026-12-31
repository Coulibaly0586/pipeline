## Le compte admin n'est pas pour l'application

`admin` peut tout : créer et supprimer des tables, des bases, des rôles. Si l'application s'y connecte, la moindre faille (une injection SQL, un mot de passe qui fuit) donne **tout** à l'attaquant, jusqu'au `DROP DATABASE`. La règle : chaque usage a **son** rôle, avec **seulement** les droits dont il a besoin.

| Rôle | Pour | Droits sur notes |
|---|---|---|
| `admin` | les migrations de schéma, l'exploitation | tout (propriétaire) |
| `memo_app` | l'application | lire, ajouter, modifier, supprimer des lignes |
| `memo_lecture` | les tableaux de bord, l'analyse | lire seulement |

## Créer et donner des droits

```sql
CREATE ROLE memo_app LOGIN PASSWORD '…';
GRANT CONNECT ON DATABASE memo TO memo_app;
GRANT USAGE ON SCHEMA public TO memo_app;
GRANT SELECT, INSERT, UPDATE, DELETE ON notes TO memo_app;
GRANT USAGE ON SEQUENCE notes_id_seq TO memo_app;      -- pour que l'identité avance
```

Les droits sur les **lignes** (`SELECT`, `INSERT`…) ne donnent aucun droit sur la **structure** : `memo_app` ne peut ni `DROP TABLE`, ni `ALTER TABLE`, ni `CREATE TABLE` (depuis PostgreSQL 15, le schéma `public` n'accepte plus de création par défaut).

## Le mot de passe, hors du SQL versionné

Un fichier `roles.sql` va dans Git : il ne contient donc **pas** les mots de passe. On les passe à psql comme variables, depuis le `.env` :

```bash
docker compose exec -T db psql -U admin -d memo -v ON_ERROR_STOP=1 \
  -v mdp_app="$MEMO_APP_PASSWORD" < roles.sql
```

```sql
CREATE ROLE memo_app LOGIN PASSWORD :'mdp_app';     -- :'variable' est remplacé, entre guillemets
```

## Des garde-fous par rôle

Une application qui ouvre des connexions en boucle, ou une requête d'analyse qui tourne une heure, peut faire tomber toute la base. On les limite **par rôle** :

```sql
ALTER ROLE memo_app CONNECTION LIMIT 20;
ALTER ROLE memo_lecture SET statement_timeout = '30s';    -- une requête plus longue est annulée
```

## Tester les interdictions

Un droit se vérifie dans les deux sens : ce qui doit marcher marche, et **ce qui ne doit pas marcher échoue**. Un rôle trop permissif ne se voit jamais en usage normal, seulement le jour de l'incident.
