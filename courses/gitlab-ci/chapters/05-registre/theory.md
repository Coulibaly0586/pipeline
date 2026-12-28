## Le registre du projet

Chaque projet GitLab a son **registre d'images** : `localhost:5050/root/memo` dans ce lab. Le job n'a besoin d'aucun secret à toi : GitLab lui fournit tout.

| Variable | Valeur ici |
|---|---|
| `CI_REGISTRY` | `localhost:5050` |
| `CI_REGISTRY_IMAGE` | `localhost:5050/root/memo` |
| `CI_REGISTRY_USER`, `CI_REGISTRY_PASSWORD` | un identifiant **valable le temps du job** |

```yaml
script:
  - echo "$CI_REGISTRY_PASSWORD" | docker login -u "$CI_REGISTRY_USER" --password-stdin "$CI_REGISTRY"
  - docker build -t "$CI_REGISTRY_IMAGE:$CI_COMMIT_SHORT_SHA" .
  - docker push "$CI_REGISTRY_IMAGE:$CI_COMMIT_SHORT_SHA"
```

`--password-stdin` : le mot de passe ne passe pas en argument, où il serait visible dans la liste des processus.

## Construire une image dans un job : à quel prix ?

Un job tourne dans un conteneur ; pour construire une image, il lui faut un démon Docker. Trois façons :

| Façon | Le prix |
|---|---|
| **le socket Docker de l'hôte** monté dans le job (ce lab) | le job commande le Docker de l'hôte : il peut lancer n'importe quel conteneur, monter n'importe quel dossier. **C'est un accès root à la machine du runner.** |
| **Docker-in-Docker** (`services: [docker:dind]`) | un démon Docker par job, mais en mode **privilégié** : à peine mieux isolé |
| **sans démon** : Buildah, BuildKit sans root | pas de privilège ; un peu plus de configuration |

Le socket est le plus simple, et acceptable sur un runner **dédié** à des projets de confiance. Sur un runner partagé, jamais : n'importe quel projet pourrait prendre la main sur la machine.

## Nommer les images

| Tag d'image | Pour |
|---|---|
| `:3f9a2c1d` (le commit) | savoir **exactement** quel code tourne ; revenir en arrière |
| `:1.0.0` (la version) | ce qu'on livre et qu'on annonce, sur un **tag Git** `v1.0.0` |
| `:latest` | à éviter pour déployer : il change sous tes pieds |

Une version se publie en poussant un tag Git : le pipeline du tag (`$CI_COMMIT_TAG` vaut `v1.0.0`) pousse l'image `:1.0.0`. `${CI_COMMIT_TAG#v}` retire le `v` initial (une expansion du shell).
