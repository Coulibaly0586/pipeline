---
title: Déclencher une release sur un tag
points: 40
checks:
  - name: "Le workflow passe actionlint (syntaxe, expressions, actions)"
    run: |-
      docker run --rm -v "$PWD:/repo" -w /repo rhysd/actionlint:1.7.12 -color=false
  - name: "Le pipeline se déclenche aussi sur les tags v*"
    run: |-
      grep -c 'tags: \["v\*"\]' .github/workflows/ci.yml
    expect:
      equals: "1"
  - name: "Le job release passe par l'environnement production"
    run: |-
      grep -c 'environment: production' .github/workflows/ci.yml
    expect:
      equals: "1"
  - name: "Lui seul peut écrire dans le dépôt (contents: write)"
    run: |-
      grep -c 'contents: write' .github/workflows/ci.yml
    expect:
      equals: "1"
hints:
  - "github.token et secrets.GITHUB_TOKEN désignent le même jeton automatique."
---

Remplace `.github/workflows/ci.yml` :

```yaml
name: CI

on:
  push:
    branches: [main]
    tags: ["v*"]
  pull_request:

# Par défaut, le jeton du pipeline ne peut que lire le dépôt
permissions:
  contents: read

concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
      - uses: actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0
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
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
      - uses: actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0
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
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
      - uses: docker/setup-buildx-action@f87e5991a6d7451dcb8d9637bfbc97413f497069 # v4.4.1
      - name: Construire l'image pour l'analyser
        uses: docker/build-push-action@c3c9e263c25d99ce0380d002d59b67737d91b0dc # v7.4.0
        with:
          context: .
          load: true
          tags: memo-ci:analyse
          cache-from: type=gha
          cache-to: type=gha,mode=max
      - name: Analyser l'image (Trivy) - bloque sur une faille critique corrigeable
        uses: aquasecurity/trivy-action@ed142fd0673e97e23eac54620cfb913e5ce36c25 # v0.36.0
        with:
          image-ref: memo-ci:analyse
          severity: CRITICAL
          ignore-unfixed: true
          exit-code: "1"
      - name: Connexion à GHCR
        if: github.event_name != 'pull_request'
        uses: docker/login-action@8aa5831fb8d48d8f76594c7ddde61ae58019f550 # v4.8.0
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      - name: Étiquettes de l'image
        id: meta
        uses: docker/metadata-action@dc802804100637a589fabce1cb79ff13a1411302 # v6.2.0
        with:
          images: ghcr.io/${{ github.repository }}
          tags: |
            type=ref,event=branch
            type=sha
            type=semver,pattern={{version}}
      - name: Publier
        uses: docker/build-push-action@c3c9e263c25d99ce0380d002d59b67737d91b0dc # v7.4.0
        with:
          context: .
          push: ${{ github.event_name != 'pull_request' }}
          tags: ${{ steps.meta.outputs.tags }}
          labels: ${{ steps.meta.outputs.labels }}
          cache-from: type=gha

  release:
    if: startsWith(github.ref, 'refs/tags/v')
    needs: image
    runs-on: ubuntu-latest
    environment: production
    permissions:
      contents: write
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
      - name: Créer la release GitHub
        env:
          GH_TOKEN: ${{ github.token }}
        run: gh release create "$GITHUB_REF_NAME" --generate-notes --title "Mémo $GITHUB_REF_NAME"
```

```bash
cd ~/memo-ci
nano .github/workflows/ci.yml
docker run --rm -v "$PWD:/repo" -w /repo rhysd/actionlint:1.7.12 -color=false && echo "actionlint : rien à signaler"
git commit -am "CD : release sur les tags v*"
git push
```
