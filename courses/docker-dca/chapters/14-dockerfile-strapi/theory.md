## Les spécificités de Strapi V5

- Strapi a une **étape de build** : `strapi build` compile **l'interface d'administration** (React).
- Certaines dépendances sont **natives** (C/C++) : `sharp` (images), modules compilés par **node-gyp**. Il faut des **outils de compilation** (`python3`, `make`, `g++` = `build-base` sur Alpine) **au build**, mais **pas à l'exécution**.

## Les 2 étapes

1. **builder** : outils de compilation, `npm ci`, `strapi build`, puis `npm prune --omit=dev`.
2. **runner** : image minimale **sans outils de build**, seulement les bibliothèques d'exécution (`vips` pour sharp).

## Le script d'entrée (entrypoint)

Un pattern très courant :

```sh
#!/bin/sh
set -e          # s'arrêter à la première erreur
# ... préparations ...
exec "$@"       # remplacer le shell par la commande du CMD
```

- `"$@"` = les arguments reçus = le **CMD**. `ENTRYPOINT ["entrypoint.sh"]` + `CMD ["npm","run","start"]` exécute donc `entrypoint.sh npm run start`.
- **`exec`** : la commande remplace le shell et devient le **PID 1**, elle reçoit les signaux.

## tini

Un petit **init** : en PID 1, il transmet les signaux et récupère les processus zombies. Équivalent : `docker run --init`.

## « Strapi démarre avant Postgres »

Si Postgres n'est pas prêt, Strapi plante. Deux protections :

1. dans l'entrypoint : une boucle `nc -z postgres 5432` (ce chapitre) ;
2. dans Compose : healthcheck + `depends_on: condition: service_healthy` (chapitre 34).
