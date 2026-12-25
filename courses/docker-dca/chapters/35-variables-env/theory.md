## Pourquoi externaliser les variables ?

- Le fichier Compose est **versionné dans Git** : aucune valeur sensible ne doit y être écrite en dur.
- Un seul fichier **`.env`** centralise la configuration de la stack. Il **n'est jamais commité** (`.gitignore`).
- Le fichier **`.env.example`**, lui, est versionné : il **documente** les variables attendues, avec des valeurs factices.

## Deux mécanismes à ne pas confondre

| | **Interpolation** `${VAR}` | **`env_file:`** |
|---|---|---|
| Quoi | Compose remplace `${VAR}` **dans le YAML** | injecte toutes les variables d'un fichier **dans le conteneur** |
| Source | le `.env` **à côté du docker-compose.yml**, et le shell | le fichier indiqué |
| Pour vérifier | `docker compose config` | `docker compose exec <service> env` |

Syntaxes utiles :

- `${VAR}` : la valeur (vide si absente, avec un avertissement) ;
- `${VAR:-defaut}` : une valeur par défaut ;
- `${VAR:?message}` : une **erreur** si la variable est absente.

Priorité : une variable du **shell** l'emporte sur le fichier `.env`.

## .env ou secret Docker ?

| `.env` | **Secret Docker** |
|---|---|
| configuration **non sensible** : domaines, noms de base, tags d'images | **identifiants** : mots de passe, clés, jetons |
| devient une variable d'environnement, **visible dans `docker inspect`** | monté comme **fichier** dans `/run/secrets/<nom>`, absent d'inspect |

```yaml
services:
  postgres:
    environment:
      POSTGRES_PASSWORD_FILE: /run/secrets/db_password   # l'image postgres sait lire *_FILE
    secrets: [db_password]
secrets:
  db_password:
    file: ./secrets/db_password.txt
```

Strapi ne sait pas lire de `*_FILE` : pour la formation, ses secrets restent dans `.env`. Retiens le principe pour l'examen et la production.

> ⚠️ Le mot de passe de Postgres n'est lu qu'à la **création** de la base. Changer `POSTGRES_PASSWORD` sur un volume existant ne change rien : `down -v` en formation, `ALTER USER` en production.
