Un **Dockerfile** est la recette de l'image : une liste d'instructions **exécutées de haut en bas** par `docker build`.

## Les instructions à connaître

| Instruction | Rôle | Crée un layer ? |
|---|---|---|
| `FROM` | image de base (**toujours la 1re**) | - |
| `WORKDIR` | dossier courant (créé s'il n'existe pas) | métadonnée |
| `COPY` | copier des fichiers du **contexte** vers l'image | ✅ |
| `ADD` | comme COPY + décompresse les .tar + URL → **préférer COPY** | ✅ |
| `RUN` | exécuter une commande **pendant le build** | ✅ |
| `ENV` | variable d'environnement (build **et** exécution) | métadonnée |
| `ARG` | variable **uniquement pendant le build** (chapitre 15) | - |
| `EXPOSE` | **documente** le port (n'ouvre rien !) | métadonnée |
| `USER` | utilisateur qui exécute la suite | métadonnée |
| `CMD` | commande **par défaut** au lancement | métadonnée |
| `ENTRYPOINT` | commande **fixe** au lancement | métadonnée |

## RUN vs CMD : le piège classique

- `RUN npm install` → s'exécute **une fois, au build**. Le résultat est figé dans l'image.
- `CMD ["npm","start"]` → s'exécute **à chaque démarrage** du conteneur.

## CMD vs ENTRYPOINT

| | CMD | ENTRYPOINT |
|---|---|---|
| Rôle | commande par défaut | commande fixe |
| `docker run image autre-chose` | **remplacée** par `autre-chose` | `autre-chose` est **ajouté en argument** |

Combinés : **ENTRYPOINT = l'exécutable, CMD = ses arguments par défaut.**

```dockerfile
ENTRYPOINT ["node"]
CMD ["server.js"]        # docker run img          → node server.js
                         # docker run img debug.js → node debug.js
```

## Forme exec vs forme shell

- **exec** `CMD ["node","server.js"]` → node est le **PID 1** et reçoit les signaux : `docker stop` est propre. ✅
- **shell** `CMD node server.js` → c'est `/bin/sh` le PID 1, node ne reçoit pas SIGTERM : `docker stop` attend 10 s puis tue. ❌

## Le contexte de build et `.dockerignore`

`docker build .` → le `.` est le **contexte** : tout le dossier est envoyé au daemon, et `COPY` ne peut copier **que** ce qu'il contient.

**`.dockerignore`** exclut des fichiers (comme `.gitignore`) : `node_modules`, `.git`, `.env`… Résultat : build plus rapide, image plus propre, **pas de secrets dans l'image**.
