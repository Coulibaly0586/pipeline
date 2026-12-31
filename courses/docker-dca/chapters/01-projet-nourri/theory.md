**Nourri** est un site de recettes, en 4 services :

| Service | Rôle | Port | Image (à la fin) |
|---|---|---|---|
| **Traefik** | reverse proxy HTTPS, **point d'entrée unique** | 80 / 443 | `traefik` (officielle) |
| **Next.js** | frontend React, rendu côté serveur | 3000 | `nourri-nextjs` (**construite par toi**) |
| **Strapi V5** | CMS et API (`/api/recettes`) | 1337 | `nourri-strapi` (**construite par toi**) |
| **PostgreSQL** | base de données | 5432 | `postgres:16-alpine` (officielle) |

## Le schéma cible

![Traefik reçoit le HTTPS et répartit vers Next.js et Strapi ; PostgreSQL reste dans le réseau interne ; deux volumes gardent les données.](/schemas/docker-dca/01-nourri.svg)

- **2 réseaux** : `web` (trafic public, Traefik) et `internal` (communication privée entre services).
- **2 volumes nommés** : `postgres_data` et `strapi_uploads`, pour que les données survivent aux conteneurs.

> ⚠️ PostgreSQL n'est **que** sur le réseau `internal` : une base de données ne doit jamais être joignable depuis l'extérieur.

## Du départ à l'arrivée

1. **Départ** : le code des applications, **sans aucun fichier Docker**, comme s'il était installé à la main sur un serveur.
2. **Arrivée** : services conteneurisés, Traefik configuré, images versionnées et signées dans un registre privé, logs maîtrisés, données persistées.

Les noms `strapi` et `postgres` ne sont pas des hasards : ce seront les **noms DNS** des conteneurs (chapitre 25).
