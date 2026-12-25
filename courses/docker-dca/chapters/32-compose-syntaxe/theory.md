## Pourquoi Docker Compose ?

Tu viens de le vivre (chapitres 22 à 29) : lancer 4 conteneurs à la main, c'est **long**, plein d'options, et **source d'erreurs** (ordre, réseaux, un `-e` oublié…).

- Compose **centralise toute la configuration dans un seul fichier YAML** : `docker-compose.yml` (ou `compose.yaml`).
- La stack démarre en **une seule commande** : `docker compose up -d`.
- Le fichier est **versionné dans Git** : c'est la documentation vivante de l'infrastructure.

## Les blocs de premier niveau

```yaml
name: nourri      # nom du projet (préfixe des ressources)

services:         # chaque conteneur de la stack
networks:         # les réseaux
volumes:          # la persistance
secrets:          # les fichiers sensibles, montés dans /run/secrets/
```

## Un service = les options de docker run, en YAML

| `docker run` | Compose |
|---|---|
| `--name` | le nom du service (c'est aussi son **nom DNS**) |
| l'image | `image:` ou `build:` |
| `-p 80:80` | `ports:` |
| `-e X=1` | `environment:` |
| `-v vol:/data` | `volumes:` |
| `--network` | `networks:` |
| `--restart` | `restart:` |
| `-l` | `labels:` |
| `--memory` / `--cpus` | `deploy.resources.limits` |

## Ce que Compose fait pour toi

- Un réseau `<projet>_default` si tu n'en déclares aucun.
- Il **préfixe** les ressources : le volume `postgres_data` du projet `nourri` devient `nourri_postgres_data`.
- Les conteneurs s'appellent `<projet>-<service>-<numéro>` : `nourri-postgres-1`.
- `docker compose config` **valide** le fichier et affiche sa version finale.

> ⚠️ Les pièges YAML : l'indentation se fait **en espaces** (jamais de tabulation), un espace après `:`, et des guillemets autour de ce qui pourrait être mal interprété : `"1337:1337"`, `"1.0"`, `"yes"`.
