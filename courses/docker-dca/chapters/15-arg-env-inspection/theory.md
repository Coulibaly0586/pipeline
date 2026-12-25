## ARG vs ENV

| | `ARG` | `ENV` |
|---|---|---|
| Disponible pendant le **build** | ✅ | ✅ |
| Disponible à l'**exécution** (dans le conteneur) | ❌ | ✅ |
| Valeur changée par | `docker build --build-arg NOM=val` | `docker run -e NOM=val` |
| Visible dans `docker image inspect` (Config.Env) | ❌ | ✅ |

Pour Nourri :

- **ARG** pour les URLs de build de Next.js : les variables `NEXT_PUBLIC_*` sont **gravées dans le JavaScript au build** ;
- **ENV** pour la configuration de Strapi, lue au démarrage.

Astuce : transformer un ARG en ENV avec `ARG X=defaut` puis `ENV X=${X}`.

## Portée des ARG

- Un `ARG` déclaré **avant le premier `FROM`** ne sert qu'aux lignes `FROM` : `ARG NODE_VERSION=22` puis `FROM node:${NODE_VERSION}-alpine`.
- Un ARG est **limité à l'étape** où il est déclaré : il faut le redéclarer dans chaque étape qui en a besoin.

## ⚠️ Les secrets

**Jamais de mot de passe dans ARG ni ENV** : ils restent visibles dans `docker history` et `docker inspect`.

→ Secrets au build : `RUN --mount=type=secret,id=...`. À l'exécution : variables injectées au `run`, ou secrets Docker.

## Les outils d'inspection

| Commande | Ce qu'elle montre |
|---|---|
| `docker image inspect` | tout le JSON : Env, Cmd, Entrypoint, User, ExposedPorts, Layers, Architecture… |
| `docker history` | chaque layer : l'instruction qui l'a créé et sa taille |
| `docker image ls --digests` | le digest sha256, identité unique du contenu |
| `--format '{{...}}'` | extraire un seul champ (templates Go) |
