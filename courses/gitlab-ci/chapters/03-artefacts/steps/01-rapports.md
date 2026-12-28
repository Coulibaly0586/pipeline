---
title: Un rapport de tests et un cache
points: 40
checks:
  - name: "Le dernier pipeline de main a réussi"
    run: |-
      curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/pipelines?ref=main&per_page=1" -H "PRIVATE-TOKEN: $(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-)" | python3 -c "import json, sys; print(json.load(sys.stdin)[0]['status'])"
    expect:
      equals: "success"
  - name: "GitLab a lu le rapport de tests : tous passent"
    run: |-
      T=$(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-); p=$(curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/pipelines?ref=main&status=success&per_page=1" -H "PRIVATE-TOKEN: $T" | python3 -c "import json, sys; print(json.load(sys.stdin)[0]['id'])"); curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/pipelines/$p/test_report_summary" -H "PRIVATE-TOKEN: $T" | python3 -c "import json, sys; t=json.load(sys.stdin)['total']; print(t['count'] > 0 and t['failed'] == 0 and t['error'] == 0)"
    expect:
      equals: "True"
  - name: "Le lint a retrouvé son cache (Successfully extracted cache)"
    run: |-
      T=$(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-); for j in $(curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/jobs?scope=success&per_page=50" -H "PRIVATE-TOKEN: $T" | python3 -c "import json, sys; [print(x['id']) for x in json.load(sys.stdin) if x['name'] == 'lint']"); do curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/jobs/$j/trace" -H "PRIVATE-TOKEN: $T" | grep -q "Successfully extracted cache" && echo "retrouvé" && break; done
    expect:
      equals: "retrouvé"
hints:
  - "Le rapport n'est lu que s'il est déclaré dans artifacts: reports: junit."
  - "Le premier pipeline remplit le cache ; c'est le suivant qui le retrouve."
---

Le nouveau `memo/.gitlab-ci.yml` : une image par défaut, un cache pour `pip`, et pytest qui écrit un rapport JUnit.

```yaml
stages: [lint, test]

default:
  image: python:3.13-slim

variables:
  PIP_CACHE_DIR: "$CI_PROJECT_DIR/.cache/pip"   # pip range ses téléchargements dans le dossier du projet

lint:
  stage: lint
  cache:
    key:
      files: [requirements-dev.txt]
    paths: [.cache/pip]
  script:
    - pip install --quiet -r requirements-dev.txt
    - ruff check .

tests:
  stage: test
  script:
    - pip install --quiet pytest==9.2.0
    - python -m pytest tests --junitxml=rapport-tests.xml
  artifacts:
    when: always
    reports:
      junit: rapport-tests.xml
    expire_in: 1 week
```

pytest sait lancer les tests écrits avec `unittest` : rien à changer dans `tests/`.

```bash
cd ~/memo-gitlab/memo
git commit -am "CI : rapport de tests et cache pip"
git push
```

Dans le pipeline, l'onglet **Tests** détaille chaque test. Relance ensuite le pipeline (bouton **Run pipeline** sur `main`, ou un commit vide) pour voir le cache servir :

```bash
cd ~/memo-gitlab/memo
git commit --allow-empty -m "CI : relance (cache)"
git push
```

Dans le journal du job `lint` : `Checking cache for …`, puis `Successfully extracted cache`.
