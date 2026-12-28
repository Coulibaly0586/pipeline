## GitLab et GitHub Actions

GitLab réunit au même endroit le dépôt Git, les merge requests, le registre d'images et l'intégration continue. Beaucoup d'entreprises françaises l'hébergent **elles-mêmes** : c'est exactement ce que fait ce cours, sur ta machine.

| GitHub Actions | GitLab CI |
|---|---|
| `.github/workflows/*.yml` | **un** fichier `.gitlab-ci.yml` à la racine |
| workflow | **pipeline** |
| job, steps | **job**, `script` (une liste de commandes) |
| `needs` | `stages` (des étapes dans l'ordre), et `needs` pour aller plus vite |
| runner hébergé par GitHub | **runner** : chez GitLab.com, ou le tien |
| secrets | **variables CI/CD** (masquées, protégées) |
| pull request | **merge request** |

## Les pièces

```
 toi ── git push ──► GitLab (le projet, le .gitlab-ci.yml)
                        │ crée un pipeline : des jobs, par étapes
                        ▼
                     runner ── « un job pour moi ? » (il interroge GitLab)
                        │ exécuteur Docker : un conteneur neuf par job
                        ▼
                     conteneur python:3.13-slim ── clone, script, artefacts ──► GitLab
```

- Le **runner** est un programme qui demande des jobs à GitLab, les exécute, et renvoie le résultat. C'est lui qui se connecte à GitLab, jamais l'inverse : il peut tourner derrière un pare-feu.
- L'**exécuteur** dit comment le runner exécute un job. Avec **docker**, chaque job tourne dans un conteneur neuf, à partir de l'image choisie (`image: python:3.13-slim`) : rien ne traîne d'un job à l'autre.
- Le runner s'enregistre avec un **jeton de runner** (`glrt-…`), obtenu en créant le runner dans GitLab.

## Le jeton d'accès personnel

Pour parler à l'**API** de GitLab (créer un projet, lire un pipeline) et pousser en HTTP, on utilise un **jeton d'accès personnel** (`glpat-…`), avec des **portées** (*scopes*) limitées et une **date d'expiration**.

> ⚠️ Un jeton est un mot de passe. Il vit dans `.env` (lisible par toi seul) et dans l'aide aux identifiants de Git, **jamais** dans une URL de dépôt ni dans un fichier commité.

## Le réseau de ce lab

GitLab répond sur `http://localhost:8929` (et son registre d'images sur `localhost:5050`). Le runner et ses jobs tournent avec le **réseau de l'hôte** : pour eux, `localhost:8929` est bien GitLab, comme pour toi. C'est un choix de lab, simple ; en production, GitLab a un vrai nom et du HTTPS.

GitLab est gourmand : compte **4 Go de mémoire** libres, et quelques minutes au premier démarrage.
