## Le problème

Une image qui contient **les outils de build** (compilateurs, gestionnaires de paquets, dépendances de développement) est :

- **lourde** : une image Next.js naïve dépasse facilement **1 Go** ;
- **risquée** : chaque outil embarqué est une surface d'attaque, avec ses propres CVE.

Il faut un environnement **riche pour construire**, mais **minimal pour exécuter**.

## Le principe

- **Plusieurs `FROM`** dans un seul Dockerfile = plusieurs **étapes** (*stages*), que l'on peut **nommer** : `FROM node:22-alpine AS builder`.
- Une étape récupère des fichiers d'une autre avec **`COPY --from=<étape>`**.
- **Seule la dernière étape** devient l'image finale. Tout le reste est **jeté**.

```
 ┌──────── deps ────────┐   ┌────── builder ──────┐   ┌────── runner ──────┐
 │ package*.json        │──►│ node_modules        │   │                    │
 │ npm ci → node_modules│   │ + code source       │──►│ .next/standalone   │
 └──────────────────────┘   │ npm run build       │   │ .next/static       │
        JETÉ                └─────────────────────┘   │ public             │
                                   JETÉ               │ USER non-root      │
                                                      └────────────────────┘
                                                        = IMAGE FINALE
```

## Les leviers de réduction de taille

| Levier | Effet |
|---|---|
| `node:22` → **`node:22-alpine`** | Alpine (~5 Mo) au lieu d'une Debian complète |
| Ne garder que le **résultat du build** | sources, cache npm et devDependencies disparaissent |
| **`output: "standalone"`** (Next.js) | un `server.js` + uniquement les `node_modules` réellement utilisés |

> ⚠️ **Piège d'examen** : le cache de build (chapitre 12) accélère le build mais **ne réduit pas** la taille de l'image.

## Options utiles

- `docker build --target builder .` → s'arrêter à une étape (pour déboguer).
- `COPY --from=nginx:alpine /etc/nginx/nginx.conf .` → copier depuis **n'importe quelle image**.
- `COPY --chown=user:group` → fixer le propriétaire pendant la copie.
