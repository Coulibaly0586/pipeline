## Ce qui encombre le disque

- les **images inutilisées** et les **dangling** (`<none>:<none>`) laissées par les builds ;
- les **volumes orphelins**, surtout les anonymes ;
- les **conteneurs arrêtés** non supprimés, avec leur couche en écriture et leurs logs ;
- le **cache de build** (BuildKit), souvent plusieurs Go.

## Les commandes de nettoyage

| Commande | Supprime |
|---|---|
| `docker container prune` | les conteneurs arrêtés |
| `docker image prune` | les images **dangling** seulement |
| `docker image prune -a` | **toutes** les images qu'aucun conteneur n'utilise |
| `docker volume prune` | les volumes **anonymes** inutilisés (Docker 23 et plus) |
| `docker volume prune -a` | **tous** les volumes inutilisés, **nommés compris** ⚠️ |
| `docker network prune` | les réseaux inutilisés |
| `docker builder prune` | le cache de build |
| `docker system prune` | conteneurs arrêtés, réseaux, images dangling, cache |
| `docker system prune -a --volumes` | 💣 **tout** ce qui n'est pas utilisé |

Options utiles : `-f` (sans confirmation), `--filter "until=24h"`, `--filter "label=…"`.

> ⚠️ Un volume est « utilisé » tant qu'un conteneur y est rattaché, **même arrêté**. Le danger, c'est le moment où le conteneur de la base a été **supprimé**, par exemple pendant une mise à jour : son volume n'est plus rattaché à rien, et un `docker volume prune -a` lancé à ce moment-là supprime **la base de données**. Toujours `docker system df` et un coup d'œil **avant**, et jamais d'automatisation qui touche aux volumes.

## La bonne pratique

Automatiser un nettoyage **prudent**, par exemple une tâche hebdomadaire `docker image prune -af --filter "until=168h"`, et **ne jamais** automatiser la suppression des volumes.
