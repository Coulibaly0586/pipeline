---
title: Des modèles de jobs
points: 35
checks:
  - name: "ci/modeles.yml définit les modèles .python, .docker et .sur-main"
    run: |-
      grep -cE '^\.(python|docker|sur-main):' memo/ci/modeles.yml
    expect:
      equals: "3"
  - name: ".gitlab-ci.yml l'inclut, et ses jobs l'étendent"
    run: |-
      echo "$(grep -c 'local: ci/modeles.yml' memo/.gitlab-ci.yml) $(grep -c '^  extends:' memo/.gitlab-ci.yml)" | awk '{print ($1 == 1 && $2 >= 5) ? "oui" : "non"}'
    expect:
      equals: "oui"
  - name: "Le dernier pipeline de main a réussi"
    run: |-
      curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/pipelines?ref=main&per_page=1" -H "PRIVATE-TOKEN: $(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-)" | python3 -c "import json, sys; print(json.load(sys.stdin)[0]['status'])"
    expect:
      equals: "success"
hints:
  - "Un nom de job qui commence par un point n'est jamais exécuté : c'est un modèle."
  - "Dans l'interface, Build → Pipeline editor → Full configuration montre le fichier une fois les include et extends appliqués."
---

Les modèles, `memo/ci/modeles.yml` :

```bash
mkdir -p ~/memo-gitlab/memo/ci
```

```yaml
# Des modèles de jobs : le point initial les cache, ils ne sont jamais exécutés seuls

.python:
  image: python:3.13-slim
  variables:
    PIP_CACHE_DIR: "$CI_PROJECT_DIR/.cache/pip"
  cache:
    key:
      files: [requirements-dev.txt]
    paths: [.cache/pip]

.docker:
  image: docker:29.10.1-cli
  before_script:
    - echo "$CI_REGISTRY_PASSWORD" | docker login -u "$CI_REGISTRY_USER" --password-stdin "$CI_REGISTRY"

.sur-main:
  rules:
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH
```

Et le pipeline, réécrit avec eux : remplace **tout** `memo/.gitlab-ci.yml` par :

```yaml
include:
  - local: ci/modeles.yml

stages: [lint, test, build, deploy]

workflow:
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
    - if: $CI_COMMIT_BRANCH && $CI_OPEN_MERGE_REQUESTS
      when: never
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH
    - if: $CI_COMMIT_TAG

lint:
  extends: .python
  stage: lint
  script:
    - pip install --quiet -r requirements-dev.txt
    - ruff check .

tests:
  extends: .python
  stage: test
  needs: []
  script:
    - pip install --quiet pytest==9.2.0
    - python -m pytest tests --junitxml=rapport-tests.xml
  artifacts:
    when: always
    reports:
      junit: rapport-tests.xml
    expire_in: 1 week

paquet:
  extends: [.python, .sur-main]
  stage: build
  needs: [tests]
  script:
    - mkdir -p dist
    - tar czf "dist/memo-$CI_COMMIT_SHORT_SHA.tar.gz" memo.py Dockerfile README.md
  artifacts:
    paths: [dist/]
    expire_in: 1 week

verifier:
  extends: [.python, .sur-main]
  stage: build
  needs: [paquet]
  script:
    - ls -l dist/
    - tar tzf dist/memo-*.tar.gz

annoncer:
  extends: [.python, .sur-main]
  stage: build
  needs: [paquet]
  script:
    - test -n "$NOTIF_JETON" || { echo "NOTIF_JETON est vide"; exit 1; }
    - echo "Annonce du paquet $CI_COMMIT_SHORT_SHA, avec le jeton $NOTIF_JETON"

image-docker:
  extends: .docker
  stage: build
  needs: [tests]
  rules:
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH
    - if: $CI_COMMIT_TAG
  script:
    - docker build -t "$CI_REGISTRY_IMAGE:$CI_COMMIT_SHORT_SHA" .
    - docker push "$CI_REGISTRY_IMAGE:$CI_COMMIT_SHORT_SHA"
    - |
      if [ -n "$CI_COMMIT_TAG" ]; then
        docker tag "$CI_REGISTRY_IMAGE:$CI_COMMIT_SHORT_SHA" "$CI_REGISTRY_IMAGE:${CI_COMMIT_TAG#v}"
        docker push "$CI_REGISTRY_IMAGE:${CI_COMMIT_TAG#v}"
      fi
```

Le même pipeline, plus court à lire, et chaque réglage à un seul endroit.

```bash
cd ~/memo-gitlab/memo
git add ci/modeles.yml .gitlab-ci.yml
git commit -m "CI : des modèles de jobs (include, extends)"
git push
```
