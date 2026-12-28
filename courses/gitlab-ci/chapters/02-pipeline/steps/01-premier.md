---
title: Lint et tests à chaque push
points: 40
checks:
  - name: "GitLab trouve le .gitlab-ci.yml valide"
    run: |-
      python3 -c "import json; print(json.dumps({'content': open('memo/.gitlab-ci.yml').read()}))" | curl -s -X POST "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/ci/lint" -H "PRIVATE-TOKEN: $(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-)" -H "Content-Type: application/json" -d @- | python3 -c "import json, sys; print(json.load(sys.stdin)['valid'])"
    expect:
      equals: "True"
  - name: "Le dernier pipeline de main a réussi"
    run: |-
      curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/pipelines?ref=main&per_page=1" -H "PRIVATE-TOKEN: $(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-)" | python3 -c "import json, sys; print(json.load(sys.stdin)[0]['status'])"
    expect:
      equals: "success"
  - name: "Il contient les jobs lint (étape lint) et tests (étape test)"
    run: |-
      T=$(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-); p=$(curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/pipelines?ref=main&status=success&per_page=1" -H "PRIVATE-TOKEN: $T" | python3 -c "import json, sys; print(json.load(sys.stdin)[0]['id'])"); curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/pipelines/$p/jobs" -H "PRIVATE-TOKEN: $T" | python3 -c "import json, sys; print(sorted((j['stage'], j['name']) for j in json.load(sys.stdin) if j['name'] in ('lint', 'tests')))"
    expect:
      equals: "[('lint', 'lint'), ('test', 'tests')]"
hints:
  - "Un pipeline reste en pending : le runner est-il en ligne ? docker compose logs runner"
  - "« yaml invalid » : l'indentation compte, deux espaces, jamais de tabulation."
---

Le pipeline de Mémo, `memo/.gitlab-ci.yml` :

```yaml
stages: [lint, test]

lint:
  stage: lint
  image: python:3.13-slim
  script:
    - pip install --quiet -r requirements-dev.txt
    - ruff check .

tests:
  stage: test
  image: python:3.13-slim
  script:
    - python -m unittest discover -s tests -v
```

```bash
cd ~/memo-gitlab/memo
git add .gitlab-ci.yml
git commit -m "CI : lint et tests"
git push
```

Dans l'interface, **Build → Pipelines** : le pipeline passe de `pending` à `running`, puis `passed`. Clique sur un job pour lire son journal : le clone, l'image, puis chaque commande du `script`.

Le même suivi par l'API, avec une petite fonction à garder sous la main :

```bash
cd ~/memo-gitlab
pipelines() {
  curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/pipelines?ref=main&per_page=${1:-3}" \
    -H "PRIVATE-TOKEN: $(grep '^GITLAB_TOKEN=' ~/memo-gitlab/.env | cut -d= -f2-)" \
    | python3 -c "import json, sys; [print(p['id'], p['status'], p['sha'][:8]) for p in json.load(sys.stdin)]"
}
pipelines
```
