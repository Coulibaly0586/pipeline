---
title: Construire et publier l'image
points: 45
checks:
  - name: "Les jobs du runner reçoivent le socket Docker"
    run: |-
      docker compose exec -T runner grep -c '/var/run/docker.sock:/var/run/docker.sock' /etc/gitlab-runner/config.toml
    expect:
      equals: "1"
  - name: "Le registre contient l'image du commit de main"
    run: |-
      T=$(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-); sha=$(curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/pipelines?ref=main&status=success&per_page=1" -H "PRIVATE-TOKEN: $T" | python3 -c "import json, sys; print(json.load(sys.stdin)[0]['sha'][:8])"); curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/registry/repositories?tags=true" -H "PRIVATE-TOKEN: $T" | python3 -c "import json, sys; print('$sha' in [t['name'] for r in json.load(sys.stdin) for t in r.get('tags', [])])"
    expect:
      equals: "True"
  - name: "Le job image-docker se connecte avec --password-stdin"
    run: |-
      cat memo/.gitlab-ci.yml memo/ci/*.yml 2> /dev/null | grep -c 'docker login -u "$CI_REGISTRY_USER" --password-stdin "$CI_REGISTRY"'
    expect:
      gt: 0
hints:
  - "« Cannot connect to the Docker daemon » : le socket n'est pas monté dans les jobs (volumes du config.toml du runner)."
  - "Le runner relit seul son config.toml : pas besoin de le redémarrer."
---

Les jobs du runner reçoivent le socket Docker de l'hôte : ajoute-le aux `volumes` de sa configuration (lis d'abord la théorie : c'est un accès root à la machine).

```bash
cd ~/memo-gitlab
docker compose exec runner sed -i 's#volumes = \["/cache"\]#volumes = ["/cache", "/var/run/docker.sock:/var/run/docker.sock"]#' /etc/gitlab-runner/config.toml
docker compose exec runner grep volumes /etc/gitlab-runner/config.toml
```

Le job `image-docker`, à la fin de `memo/.gitlab-ci.yml` : sur `main` et sur les tags, après les tests.

```yaml
image-docker:
  stage: build
  image: docker:29.10.1-cli
  needs: [tests]
  rules:
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH
    - if: $CI_COMMIT_TAG
  script:
    - echo "$CI_REGISTRY_PASSWORD" | docker login -u "$CI_REGISTRY_USER" --password-stdin "$CI_REGISTRY"
    - docker build -t "$CI_REGISTRY_IMAGE:$CI_COMMIT_SHORT_SHA" .
    - docker push "$CI_REGISTRY_IMAGE:$CI_COMMIT_SHORT_SHA"
```

Attention au nom : `image:` en début de ligne n'est **pas** un job, c'est le mot-clé global (l'image par défaut, l'ancienne forme de `default: image`). D'où `image-docker`.

```bash
cd ~/memo-gitlab/memo
git commit -am "CI : l'image Docker dans le registre"
git push
```

Dans l'interface : **Deploy → Container Registry**, l'image `root/memo` avec le tag du commit.
