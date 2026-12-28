---
title: Une version, sur un tag Git
points: 35
checks:
  - name: "Le pipeline du tag v1.0.0 a réussi"
    run: |-
      curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/pipelines?ref=v1.0.0&per_page=1" -H "PRIVATE-TOKEN: $(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-)" | python3 -c "import json, sys; print(json.load(sys.stdin)[0]['status'])"
    expect:
      equals: "success"
  - name: "Le registre contient l'image 1.0.0"
    run: |-
      curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/registry/repositories?tags=true" -H "PRIVATE-TOKEN: $(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-)" | python3 -c "import json, sys; print('1.0.0' in [t['name'] for r in json.load(sys.stdin) for t in r.get('tags', [])])"
    expect:
      equals: "True"
  - name: "L'image 1.0.0 démarre et répond"
    run: |-
      docker rm -f essai-1-0-0 > /dev/null 2>&1; docker run -d --name essai-1-0-0 -p 127.0.0.1:8099:8080 localhost:5050/root/memo:1.0.0 > /dev/null && sleep 3 && curl -s http://127.0.0.1:8099/sante; docker rm -f essai-1-0-0 > /dev/null 2>&1
    expect:
      contains: '"statut": "ok"'
hints:
  - "${CI_COMMIT_TAG#v} transforme v1.0.0 en 1.0.0."
  - "Pour tirer l'image sur ta machine : docker login localhost:5050 -u root (avec le jeton de .env comme mot de passe)."
---

Sur un tag, l'image reçoit aussi le numéro de version. Ajoute ces lignes à la fin du `script` du job `image-docker` :

```yaml
    - |
      if [ -n "$CI_COMMIT_TAG" ]; then
        docker tag "$CI_REGISTRY_IMAGE:$CI_COMMIT_SHORT_SHA" "$CI_REGISTRY_IMAGE:${CI_COMMIT_TAG#v}"
        docker push "$CI_REGISTRY_IMAGE:${CI_COMMIT_TAG#v}"
      fi
```

```bash
cd ~/memo-gitlab/memo
git commit -am "CI : l'image prend le numéro de version sur un tag"
git push
git tag -a v1.0.0 -m "Mémo 1.0.0"
git push origin v1.0.0
```

Le tag déclenche son propre pipeline (la règle `$CI_COMMIT_TAG` du workflow). Une fois vert, tire et lance l'image de la version, depuis ta machine :

```bash
cd ~/memo-gitlab
grep '^GITLAB_TOKEN=' .env | cut -d= -f2- | docker login localhost:5050 -u root --password-stdin
docker run --rm -d --name memo-1-0-0 -p 127.0.0.1:8099:8080 localhost:5050/root/memo:1.0.0
sleep 3 && curl -s http://127.0.0.1:8099/sante && docker stop memo-1-0-0
```
