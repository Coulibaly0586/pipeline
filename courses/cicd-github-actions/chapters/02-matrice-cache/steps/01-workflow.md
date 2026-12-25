---
title: Ajouter la matrice, le lint et le cache
points: 50
checks:
  - name: "Le workflow passe actionlint (syntaxe, expressions, actions)"
    run: |-
      docker run --rm -v "$PWD:/repo" -w /repo rhysd/actionlint:1.7.12 -color=false
  - name: "La matrice teste Python 3.12 et 3.13"
    run: |-
      grep -E 'python-version: \[' .github/workflows/ci.yml
    expect:
      contains: '"3.12", "3.13"'
  - name: "Un job lint lance Ruff avec le cache pip"
    run: |-
      grep -c -e 'ruff check' -e 'cache: pip' .github/workflows/ci.yml
    expect:
      gt: 1
  - name: "Les pipelines dépassés sont annulés (concurrency)"
    run: |-
      grep -c 'cancel-in-progress: true' .github/workflows/ci.yml
    expect:
      equals: "1"
hints:
  - "Ruff lit sa configuration dans pyproject.toml : rien à ajouter dans le workflow."
---

Remplace `.github/workflows/ci.yml` :

```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:

# Un nouveau push annule le pipeline en cours sur la même branche
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: "3.13"
          cache: pip
          cache-dependency-path: requirements-dev.txt
      - run: pip install -r requirements-dev.txt
      - name: Ruff
        run: ruff check .

  tests:
    runs-on: ubuntu-latest
    strategy:
      fail-fast: false
      matrix:
        python-version: ["3.12", "3.13"]
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: ${{ matrix.python-version }}
      - name: Tests unitaires (Python ${{ matrix.python-version }})
        run: python -m unittest discover -s tests -v
```

```bash
cd ~/memo-ci
nano .github/workflows/ci.yml
docker run --rm -v "$PWD:/repo" -w /repo rhysd/actionlint:1.7.12 -color=false && echo "actionlint : rien à signaler"
git commit -am "CI : matrice Python, lint Ruff, cache pip"
```
