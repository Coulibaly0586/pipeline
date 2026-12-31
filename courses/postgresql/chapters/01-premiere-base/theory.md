## Le DevOps et la base de données

Dans beaucoup d'équipes, il n'y a pas de DBA : c'est le DevOps qui fait tourner PostgreSQL, le sauvegarde, le met à jour, et qu'on appelle quand « la base rame ». Ce cours couvre ce qu'il faut savoir pour **exploiter** une base, pas pour l'optimiser comme un spécialiste.

Le fil rouge : la base de Mémo, une table de notes, qui tourne en **PostgreSQL 17** au départ.

## PostgreSQL en conteneur

```yaml
services:
  db:
    image: postgres:17-alpine
    environment:
      POSTGRES_DB: memo
      POSTGRES_USER: admin
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:?définis POSTGRES_PASSWORD dans .env}
    volumes:
      - pg_data:/var/lib/postgresql/data
```

| Élément | Rôle |
|---|---|
| un **volume** sur le dossier des données | sans lui, la base disparaît avec le conteneur |
| `POSTGRES_PASSWORD` dans un `.env` | le mot de passe ne va jamais dans Git (`.env` dans `.gitignore`) |
| `${VAR:?message}` | Compose refuse de démarrer si la variable manque, au lieu de démarrer sans mot de passe |
| un `healthcheck` avec `pg_isready` | « le conteneur tourne » n'est pas « la base accepte les connexions » |
| le port sur `127.0.0.1` | une base n'est **jamais** exposée sur Internet |

Les variables `POSTGRES_*` ne servent **qu'à la première initialisation**, quand le volume est vide. Changer le mot de passe dans `.env` ensuite ne change rien : il faut un `ALTER ROLE`.

## psql

```bash
docker compose exec db psql -U admin -d memo
```

| Commande | Effet |
|---|---|
| `\l` | les bases |
| `\dt` | les tables |
| `\d notes` | la structure d'une table |
| `\du` | les rôles |
| `\q` | quitter |

Pour un script : `psql -tAc "SELECT …"` (sans en-têtes, sans alignement, une commande).

## Un schéma qui se défend

Les contraintes ne sont pas une formalité : c'est la base qui **refuse** une donnée fausse, quelle que soit l'application qui l'envoie.

```sql
CREATE TABLE notes (
  id       bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  texte    text        NOT NULL CHECK (length(texte) BETWEEN 1 AND 500),
  cree_le  timestamptz NOT NULL DEFAULT now()
);
```

`timestamptz` (avec fuseau) plutôt que `timestamp` : une heure sans fuseau est une source de bugs garantie dès qu'un serveur change de fuseau.
