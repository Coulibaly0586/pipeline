---
title: Recette automatique, production à la main
points: 45
checks:
  - name: "La recette tourne le dernier commit de main"
    run: |-
      T=$(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-); sha=$(curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/repository/branches/main" -H "PRIVATE-TOKEN: $T" | python3 -c "import json, sys; print(json.load(sys.stdin)['commit']['short_id'])"); echo "$(docker inspect -f '{{.Config.Image}}' memo-recette) $sha" | awk '{print ($1 == "localhost:5050/root/memo:" $2) ? "à jour" : $1 " au lieu de " $2}'
    expect:
      equals: "à jour"
  - name: "GitLab a enregistré ce déploiement dans l'environnement recette"
    run: |-
      T=$(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-); main=$(curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/repository/branches/main" -H "PRIVATE-TOKEN: $T" | python3 -c "import json, sys; print(json.load(sys.stdin)['commit']['id'])"); curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/deployments?environment=recette&status=success&order_by=id&sort=desc&per_page=1" -H "PRIVATE-TOKEN: $T" | python3 -c "import json, sys; print(json.load(sys.stdin)[0]['sha'] == '$main')"
    expect:
      equals: "True"
  - name: "La production tourne la version 1.1.0, déployée par GitLab"
    run: |-
      n=$(curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/deployments?environment=production&status=success" -H "PRIVATE-TOKEN: $(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-)" | python3 -c "import json, sys; print(len(json.load(sys.stdin)))"); echo "$(docker inspect -f '{{.Config.Image}}' memo-production) $n"
    expect:
      equals: "localhost:5050/root/memo:1.1.0 1"
  - name: "Recette et production répondent"
    run: |-
      echo "$(curl -s http://127.0.0.1:8091/sante | grep -c '"statut": "ok"') $(curl -s http://127.0.0.1:8092/sante | grep -c '"statut": "ok"')"
    expect:
      equals: "1 1"
hints:
  - "Un job when: manual attend un clic : bouton ▶ dans le pipeline du tag, ou POST /projects/root%2Fmemo/jobs/<id>/play."
  - "Le pipeline du tag reste « bloqué » tant que la production n'est pas déployée : c'est voulu."
---

Deux jobs de déploiement, à la fin de `memo/.gitlab-ci.yml` :

```yaml
deployer-recette:
  extends: [.docker, .sur-main]
  stage: deploy
  needs: [image-docker]
  environment:
    name: recette
    url: http://localhost:8091
  script:
    - docker rm -f memo-recette || true
    - docker run -d --name memo-recette --restart unless-stopped -p 127.0.0.1:8091:8080 "$CI_REGISTRY_IMAGE:$CI_COMMIT_SHORT_SHA"

deployer-production:
  extends: .docker
  stage: deploy
  needs: [image-docker]
  rules:
    - if: $CI_COMMIT_TAG
      when: manual
  environment:
    name: production
    url: http://localhost:8092
  script:
    - docker rm -f memo-production || true
    - docker run -d --name memo-production --restart unless-stopped -p 127.0.0.1:8092:8080 "$CI_REGISTRY_IMAGE:${CI_COMMIT_TAG#v}"
```

```bash
cd ~/memo-gitlab/memo
git commit -am "CI : déployer en recette (automatique) et en production (manuel)"
git push
```

Le pipeline de `main` déploie la recette : http://localhost:8091/sante. Puis une version, pour la production :

```bash
cd ~/memo-gitlab/memo
git tag -a v1.1.0 -m "Mémo 1.1.0"
git push origin v1.1.0
```

Le pipeline du tag construit l'image `1.1.0`, puis **s'arrête** devant `deployer-production` : clique sur ▶ dans l'interface, ou lance-le par l'API une fois le job prêt :

```bash
cd ~/memo-gitlab
T=$(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-)
until j=$(curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/jobs?scope=manual" -H "PRIVATE-TOKEN: $T" \
  | python3 -c "import json, sys; print([x['id'] for x in json.load(sys.stdin) if x['name'] == 'deployer-production' and x['ref'] == 'v1.1.0'][0])" 2> /dev/null); do sleep 10; done
curl -s -X POST "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/jobs/$j/play" -H "PRIVATE-TOKEN: $T" | python3 -c "import json, sys; print(json.load(sys.stdin)['status'])"
```

**Operate → Environments** : `recette` et `production`, chacun avec son commit, son pipeline et l'heure du déploiement.
