## Le résolveur DNS embarqué

- Docker embarque un serveur DNS à l'adresse **`127.0.0.11`** dans chaque conteneur.
- Chaque conteneur résout les autres **par leur nom** (nom du conteneur, ou nom du service en Compose).
- Il fonctionne **uniquement sur les réseaux créés par l'utilisateur**, pas sur le `bridge` par défaut.
- Il **respecte les réseaux** : on ne résout que les conteneurs avec qui on partage un réseau.

| Qui | joint qui | adresse |
|---|---|---|
| Traefik | Next.js | `http://nextjs:3000` |
| Next.js | Strapi | `http://strapi:1337` (variable `STRAPI_URL`) |
| Strapi | PostgreSQL | `postgres:5432` (variable `DATABASE_HOST`) |

Un alias donne un nom de plus : `--network-alias db`.

## Le DNS externe

Strapi doit joindre un serveur SMTP, Next.js une API ou un CDN : `127.0.0.11` transmet les noms inconnus aux serveurs DNS **de l'hôte** (`/etc/resolv.conf`).

> ⚠️ Si l'hôte utilise `127.0.0.53` (systemd-resolved), le conteneur ne peut pas le joindre : Docker prend alors `/run/systemd/resolve/resolv.conf`, ou se rabat sur des DNS publics.

## Les 3 niveaux de configuration

| Niveau | Où | Portée |
|---|---|---|
| Global | `daemon.json` → `"dns": ["1.1.1.1", "8.8.8.8"]` | **tous** les conteneurs de l'hôte |
| Conteneur | `docker run --dns 1.1.1.1` | **un** conteneur |
| Service | Compose → `dns:` | **un** service |

Autres options : `--dns-search`, `--add-host nom:IP` (une entrée dans le `/etc/hosts` du conteneur).
