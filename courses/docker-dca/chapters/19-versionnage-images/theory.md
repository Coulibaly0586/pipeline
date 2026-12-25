## Pourquoi versionner ?

> ⚠️ **`latest` n'est pas « la plus récente »** : c'est seulement le tag par défaut quand on n'en met pas. Avec `latest` seul, impossible de savoir quelle version tournait hier, donc impossible de revenir en arrière.

Un **tag précis** dit exactement ce qui tourne en production. C'est indispensable pour les mises à jour progressives et les retours arrière, avec Compose aujourd'hui, Swarm ou Kubernetes demain.

## Le versionnage sémantique (SemVer)

`MAJEUR.MINEUR.CORRECTIF` :

- `1.0.0` → `1.0.1` : un correctif ;
- `1.0.0` → `1.1.0` : une nouvelle fonctionnalité compatible ;
- `1.0.0` → `2.0.0` : un changement **incompatible**.

## La stratégie de nommage de Nourri

| Image | Exemple | Logique |
|---|---|---|
| Next.js | `registre/nourri-nextjs:1.0.0` | version sémantique de l'application |
| Strapi | `registre/nourri-strapi:1.0.0-alpine` | version et **variante** d'image de base |
| PostgreSQL | `registre/nourri-postgres:16` | version de la **dépendance** |

## Plusieurs tags pour une même image

Une image peut porter `1.0.0`, `1.0`, `1` et `latest` en même temps (même IMAGE ID, stockée une seule fois). Chacun choisit son niveau de suivi. En CI, on ajoute souvent l'empreinte git : `1.0.0-a1b2c3d`.

## Les labels OCI

Des métadonnées standard, lisibles avec `docker inspect` :

```dockerfile
LABEL org.opencontainers.image.version="1.0.0" \
      org.opencontainers.image.source="https://git.exemple/nourri" \
      org.opencontainers.image.title="nourri-nextjs"
```
