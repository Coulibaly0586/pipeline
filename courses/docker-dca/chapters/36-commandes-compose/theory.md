Toutes les commandes s'exécutent **dans le dossier du docker-compose.yml** (ou avec `-f fichier`, `-p projet`).

| Commande | Rôle |
|---|---|
| `docker compose up -d` | crée et démarre tout ; ne recrée que ce qui a changé |
| `docker compose up -d --build` | reconstruit les images avant |
| `docker compose up -d --force-recreate` | recrée tous les conteneurs |
| `docker compose down` | arrête et **supprime** conteneurs et réseaux, **garde les volumes** |
| `docker compose down -v` | … **et supprime les volumes** ⚠️ données perdues |
| `docker compose ps` | l'état des services, avec leur santé |
| `docker compose logs -f <service>` | les logs (de tous les services sans nom) |
| `docker compose exec <service> sh` | une commande dans un conteneur **en cours** |
| `docker compose run --rm <service> cmd` | un **nouveau** conteneur ponctuel (tâche, migration) |
| `docker compose stop` / `start` / `restart` | sans rien supprimer |
| `docker compose build` / `pull` / `push` | les images |
| `docker compose top` | les processus |
| `docker compose up -d --scale <service>=N` | N instances d'un service |

## Les limites du scale

- Impossible de dupliquer un service qui a un **`container_name`** fixe ou un **port hôte fixe** (`"3000:3000"`) : deux conteneurs ne peuvent pas prendre le même port.
- **Next.js** ne publie aucun port : il se duplique sans problème, et **Traefik répartit la charge** entre les instances, qu'il découvre par leurs labels.
- **PostgreSQL ne se duplique pas** ainsi : une base, une instance. Le vrai passage à l'échelle, c'est Swarm ou Kubernetes.

> ⚠️ `down -v` est la commande la plus dangereuse de Compose : en production, elle efface la base. En formation, on l'a utilisée volontairement pour repartir de zéro.
