## Les fichiers d'infrastructure sont du code

Un Dockerfile ou un fichier Compose décide de **comment** l'application tourne : avec quels droits, sur quelle image, exposée où. Une erreur de configuration est aussi grave qu'une faille dans le code, et elle s'analyse de la même façon, automatiquement.

## Les outils

| Outil | Ce qu'il vérifie |
|---|---|
| **Hadolint** | les bonnes pratiques du Dockerfile (`COPY` plutôt que `ADD`, `--no-cache-dir`, forme JSON de `CMD`…) et le script shell des `RUN` |
| **Trivy config** | les mauvaises configurations : utilisateur root, absence de `HEALTHCHECK`… (Dockerfile, Kubernetes, Terraform) |
| **Semgrep** | tes propres règles, y compris sur du YAML : idéal pour le Compose, que Trivy n'analyse pas |

## Un Dockerfile sûr

- une image de base **minimale** (`-slim`, distroless) et une version **précise** : moins de paquets, moins de failles ;
- un **utilisateur non-root** (`USER 10001`) : un conteneur compromis n'est pas root ;
- `COPY` des seuls fichiers utiles, après les dépendances (cache) ;
- `pip install --no-cache-dir`, `CMD ["python", "app.py"]` en forme JSON ;
- un `HEALTHCHECK` : Docker et Compose savent si l'application répond.

## Un Compose sûr

| À éviter | À la place |
|---|---|
| `privileged: true` (presque tous les droits de l'hôte) | rien, ou `cap_add` d'une seule capacité nécessaire |
| capacités Linux par défaut | `cap_drop: [ALL]` |
| système de fichiers modifiable | `read_only: true` |
| `"8000:8000"` (toutes les interfaces) | `"127.0.0.1:8000:8000"` derrière un reverse proxy |
| mot de passe dans `environment:` | un **secret** Compose : un fichier monté dans `/run/secrets/`, hors de `docker inspect` |

`security_opt: ["no-new-privileges:true"]` empêche, comme dans systemd, tout gain de privilèges dans le conteneur.

> 💡 Pour aller plus loin : épingler l'image de base par **empreinte** (`python:3.13-slim@sha256:…`) garantit qu'on reconstruit avec exactement la même image. Dependabot sait mettre ces empreintes à jour.
