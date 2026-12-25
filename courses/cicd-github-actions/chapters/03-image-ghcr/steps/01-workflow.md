---
title: Ajouter le job de publication de l'image
points: 45
checks:
  - name: "Le workflow passe actionlint (syntaxe, expressions, actions)"
    run: |-
      docker run --rm -v "$PWD:/repo" -w /repo rhysd/actionlint:1.7.12 -color=false
  - name: "Le job image attend le lint et les tests"
    run: |-
      grep -c 'needs: \[lint, tests\]' .github/workflows/ci.yml
    expect:
      equals: "1"
  - name: "Lui seul peut écrire dans le registre (packages: write)"
    run: |-
      grep -c 'packages: write' .github/workflows/ci.yml
    expect:
      equals: "1"
  - name: "Rien n'est publié depuis une pull request"
    run: |-
      grep -c "push: \${{ github.event_name != 'pull_request' }}" .github/workflows/ci.yml
    expect:
      equals: "1"
hints:
  - "secrets.GITHUB_TOKEN est fourni automatiquement : aucun secret à créer pour GHCR."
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

  image:
    needs: [lint, tests]
    runs-on: ubuntu-latest
    permissions:
      contents: read
      packages: write
    steps:
      - uses: actions/checkout@v7
      - uses: docker/setup-buildx-action@v4
      - name: Connexion à GHCR
        if: github.event_name != 'pull_request'
        uses: docker/login-action@v4
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      - name: Étiquettes de l'image
        id: meta
        uses: docker/metadata-action@v6
        with:
          images: ghcr.io/${{ github.repository }}
          tags: |
            type=ref,event=branch
            type=sha
            type=semver,pattern={{version}}
      - name: Construire et publier
        uses: docker/build-push-action@v7
        with:
          context: .
          push: ${{ github.event_name != 'pull_request' }}
          tags: ${{ steps.meta.outputs.tags }}
          labels: ${{ steps.meta.outputs.labels }}
          cache-from: type=gha
          cache-to: type=gha,mode=max
```

```bash
cd ~/memo-ci
nano .github/workflows/ci.yml
docker run --rm -v "$PWD:/repo" -w /repo rhysd/actionlint:1.7.12 -color=false && echo "actionlint : rien à signaler"
git commit -am "CD : image publiée sur GHCR"
```
