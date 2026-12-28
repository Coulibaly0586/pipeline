Une solution possible : celle du banc d'essai, appliquée et vérifiée automatiquement à chaque modification du cours. La tienne peut être différente et tout aussi juste : ce sont les vérifications qui comptent.

## Les choix importants

- Les modèles `.python`, `.docker` et `.sur-main` viennent de `root/memo` par `include: project` : rien n'est recopié.
- Pas de règle de tag dans le workflow : `stats` ne publie pas encore de versions, seulement la recette depuis `main`.
- `verifier` tourne partout ; `image-docker` et `deployer-recette` étendent `.sur-main` : une merge request ne livre rien.
- La fusion se fait par un commit de fusion (méthode par défaut) : c'est lui que la recette doit faire tourner.

## Les fichiers

`stats/.gitlab-ci.yml (étape 1)` :

```yaml
include:
  - project: root/memo
    file: ci/modeles.yml

stages: [verifier, build, deploy]

workflow:
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
    - if: $CI_COMMIT_BRANCH && $CI_OPEN_MERGE_REQUESTS
      when: never
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH

verifier:
  extends: .python
  stage: verifier
  script:
    - python -m py_compile memo.py
```

`commandes de l'étape 1` :

```bash
# Étape 1 : le projet root/stats, le code de Mémo observable, et un pipeline qui vérifie
cd ~/memo-gitlab
T=$(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-)
curl -s -X POST http://127.0.0.1:8929/api/v4/projects -H "PRIVATE-TOKEN: $T" --data "name=stats&visibility=private" > /dev/null

# (le code vient de projets/obs-memo du dépôt du cours, copié dans ~/memo-gitlab/stats)
cd stats
git init -q -b main
git remote add origin http://localhost:8929/root/stats.git
git config credential.helper '!f() { echo username=root; echo "password=$(grep ^GITLAB_TOKEN= ~/memo-gitlab/.env | cut -d= -f2-)"; }; f'
git add . && git commit -q -m "stats : Mémo observable et son pipeline"
git push -q -u origin main
```

`stats/.gitlab-ci.yml (étapes 2 et 3)` :

```yaml
include:
  - project: root/memo
    file: ci/modeles.yml

stages: [verifier, build, deploy]

workflow:
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
    - if: $CI_COMMIT_BRANCH && $CI_OPEN_MERGE_REQUESTS
      when: never
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH

# Sur tous les pipelines : le code se compile
verifier:
  extends: .python
  stage: verifier
  script:
    - python -m py_compile memo.py

# Sur main seulement : l'image, puis la recette
image-docker:
  extends: [.docker, .sur-main]
  stage: build
  needs: [verifier]
  script:
    - docker build -t "$CI_REGISTRY_IMAGE:$CI_COMMIT_SHORT_SHA" .
    - docker push "$CI_REGISTRY_IMAGE:$CI_COMMIT_SHORT_SHA"

deployer-recette:
  extends: [.docker, .sur-main]
  stage: deploy
  needs: [image-docker]
  environment:
    name: recette-stats
    url: http://localhost:8093
  script:
    - docker rm -f stats-recette || true
    - docker run -d --name stats-recette --restart unless-stopped -p 127.0.0.1:8093:8080 "$CI_REGISTRY_IMAGE:$CI_COMMIT_SHORT_SHA"
```

`commandes de l'étape 3` :

```bash
# Étape 3 : un changement par merge request ; le pipeline de la MR ne fait que vérifier
cd ~/memo-gitlab/stats
git switch -q -c version-2-1
sed -i 's/os.environ.get("MEMO_VERSION", "2.0.0")/os.environ.get("MEMO_VERSION", "2.1.0")/' memo.py
git commit -q -am "stats : version 2.1.0 par défaut"
git push -q -u origin version-2-1

cd ~/memo-gitlab
curl -s -X POST "http://127.0.0.1:8929/api/v4/projects/root%2Fstats/merge_requests" \
  -H "PRIVATE-TOKEN: $(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-)" \
  --data "source_branch=version-2-1&target_branch=main&title=Version 2.1.0" > /dev/null
# … attendre le pipeline de la MR (verifier seulement), puis fusionner :
#   PUT /projects/root%2Fstats/merge_requests/1/merge
```
