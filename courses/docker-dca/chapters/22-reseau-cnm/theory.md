## Les 3 composants du CNM

| Composant | Définition | Analogie |
|---|---|---|
| **Sandbox** | l'environnement réseau **isolé** d'un conteneur (interfaces, routes, DNS) : son namespace net | la maison |
| **Endpoint** | le **point de connexion** entre un conteneur et un réseau (une paire d'interfaces virtuelles **veth**) | la prise réseau |
| **Network** | un groupe d'endpoints qui **peuvent communiquer** entre eux | le switch |

```
 ┌─ Sandbox (nextjs) ─┐      ┌─ Sandbox (strapi) ──────────┐      ┌─ Sandbox (postgres) ┐
 │   eth0 ● endpoint  │      │ eth0 ● endpoint  eth1 ● ep. │      │      ● endpoint     │
 └────────┼───────────┘      └──────┼─────────────────┼────┘      └──────┼──────────────┘
          │                         │                 │                  │
   ═══════╧═════════ réseau web ════╧═══      ════════╧═══ réseau internal ═╧═══════
```

Un conteneur peut avoir **plusieurs endpoints**, donc être sur **plusieurs réseaux** : c'est le cas de Strapi ci-dessus.

## Les acteurs

- **Le driver réseau** implémente le type de réseau : `bridge`, `overlay`, `host`, `macvlan`… (chapitre 23).
- **Le driver IPAM** (*IP Address Management*) attribue les **sous-réseaux et les adresses IP**.
- **Docker Engine** (libnetwork) orchestre le tout.

## Les réseaux de Nourri

- **`web`** : le trafic public, avec Traefik (et Next.js, Strapi pour être joints par lui).
- **`internal`** : la communication privée (Strapi ↔ PostgreSQL, Next.js ↔ Strapi).
- **Chaque service ne voit que les réseaux auxquels il est connecté** : Traefik ne peut pas joindre Postgres.

## Les 3 réseaux par défaut

`docker network ls` montre `bridge`, `host` et `none`. Un `docker run` sans `--network` va sur **`bridge`** (le « docker0 »).

> ⚠️ Le réseau `bridge` par défaut **n'a pas de DNS** entre conteneurs : ils ne se trouvent pas par leur nom. On crée donc toujours **ses propres** réseaux.
