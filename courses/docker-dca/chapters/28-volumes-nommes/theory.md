## Pourquoi la persistance est critique

Rappel du copy-on-write (chapitre 11) : ce qu'un conteneur écrit va dans **sa couche en écriture**. **Supprimer le conteneur, c'est perdre ses données.**

- PostgreSQL doit garder ses données entre les redémarrages **et les recréations**.
- Les envois de Strapi doivent **survivre aux mises à jour de l'image** : une nouvelle version, c'est un nouveau conteneur.

## Les volumes nommés

- **Gérés par Docker**, **indépendants du cycle de vie des conteneurs**, **réutilisables** par plusieurs conteneurs.
- Emplacement : **`/var/lib/docker/volumes/<nom>/_data`**.
- Ils contournent le storage driver : **performances natives** du disque.
- Créés automatiquement par `docker run -v nom:/chemin` s'ils n'existent pas.
- Un volume **vide** monté sur un dossier non vide de l'image est **pré-rempli** avec le contenu de l'image.

## Les 3 types de montage

| Type | Syntaxe | Géré par |
|---|---|---|
| **Volume nommé** | `-v postgres_data:/var/lib/postgresql/data` | Docker |
| **Bind mount** | `-v /chemin/hote:/chemin` (chapitre 29) | toi |
| **tmpfs** | `--tmpfs /tmp` | la RAM (rien n'est conservé) |

Syntaxe explicite, plus lisible : `--mount type=volume,src=postgres_data,dst=/var/lib/postgresql/data`.

## Le piège du volume anonyme

> ⚠️ `-v /data` (sans nom) ou une instruction `VOLUME` dans le Dockerfile créent un volume au **nom aléatoire**, vite oublié : un **volume orphelin**. L'image `postgres` déclare `VOLUME /var/lib/postgresql/data` : sans `-v`, chaque conteneur Postgres laisse un volume anonyme derrière lui.

`docker rm -v <conteneur>` supprime aussi ses volumes **anonymes**, jamais les volumes nommés.
