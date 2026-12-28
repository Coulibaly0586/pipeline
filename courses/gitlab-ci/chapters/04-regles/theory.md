## Quand créer un pipeline

Sans règle, GitLab crée un pipeline à **chaque push**, sur chaque branche. Avec une merge request ouverte, on obtient vite **deux** pipelines pour le même commit : un pour la branche, un pour la merge request. Le bloc `workflow:` décide, une fois pour tout le fichier :

```yaml
workflow:
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"    # une merge request : oui
    - if: $CI_COMMIT_BRANCH && $CI_OPEN_MERGE_REQUESTS     # une branche qui a déjà une MR : non (doublon)
      when: never
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH          # main : oui
    - if: $CI_COMMIT_TAG                                   # une version (v1.0.0) : oui
```

Les règles sont lues **dans l'ordre** ; la première qui correspond décide. Si aucune ne correspond, **pas de pipeline** : une branche sans merge request n'en déclenche pas.

## Quand lancer un job

Chaque job peut avoir ses propres `rules`. Les vérifications (lint, tests) tournent partout ; ce qui **produit** ou **livre** (paquet, image, déploiement) ne tourne que sur `main` ou sur une version :

```yaml
paquet:
  rules:
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH
```

Un job peut aussi attendre un clic : `when: manual` (chapitre 6, pour la production).

## La merge request

```
branche regles ── push ──► (pas de pipeline : pas encore de MR)
                   ouvrir la MR ──► pipeline « merge_request_event » : lint, tests
                   relecture, discussion, pipeline vert
                   fusion ──► pipeline de main : lint, tests, paquet…
```

C'est le pendant de la pull request : on relit **avant** de fusionner, avec le résultat des tests sous les yeux (et le rapport JUnit du chapitre 3 dans l'onglet de la MR).

## Les variables CI/CD

Un secret (un jeton de notification, un mot de passe de déploiement) ne va **jamais** dans `.gitlab-ci.yml`. On le range dans les **variables CI/CD** du projet :

| Option | Effet |
|---|---|
| **masquée** (*masked*) | sa valeur est remplacée par `[MASKED]` dans les journaux |
| **protégée** (*protected*) | elle n'est donnée qu'aux pipelines des branches et des tags **protégés** (`main` l'est par défaut) |

Une variable protégée est donc **vide** dans le pipeline d'une merge request venue d'une branche quelconque : quelqu'un qui pousse une branche ne peut pas la lire en écrivant `echo $SECRET` dans un job.
