---
title: Écrire le premier workflow
points: 25
checks:
  - name: "Le workflow passe actionlint (syntaxe, expressions, actions)"
    run: |-
      docker run --rm -v "$PWD:/repo" -w /repo rhysd/actionlint:1.7.12 -color=false
  - name: "Il se déclenche sur les push vers main et sur les pull requests"
    run: |-
      grep -cE '^  (push|pull_request):' .github/workflows/ci.yml
    expect:
      equals: "2"
  - name: "Il lance les tests unitaires"
    run: |-
      grep -c 'python -m unittest discover' .github/workflows/ci.yml
    expect:
      gt: 0
hints:
  - "L'indentation YAML compte : deux espaces par niveau, jamais de tabulation."
  - "actionlint a besoin d'un dépôt Git : lance-le depuis ~/memo-ci."
---

Crée `.github/workflows/ci.yml` :

```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:

jobs:
  tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: "3.13"
      - name: Tests unitaires
        run: python -m unittest discover -s tests -v
```

```bash
cd ~/memo-ci
mkdir -p .github/workflows && nano .github/workflows/ci.yml
docker run --rm -v "$PWD:/repo" -w /repo rhysd/actionlint:1.7.12 -color=false && echo "actionlint : rien à signaler"
```

Casse volontairement le fichier (écris `runs-on: ubuntu-lastest`) et relance actionlint : il signale l'étiquette inconnue. Corrige, puis commite :

```bash
git add .github && git commit -m "CI : tests à chaque push"
```
