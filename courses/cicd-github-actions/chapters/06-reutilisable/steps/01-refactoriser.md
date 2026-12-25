---
title: Extraire une action composite et un workflow réutilisable
points: 50
checks:
  - name: "Les trois fichiers passent actionlint"
    run: |-
      docker run --rm -v "$PWD:/repo" -w /repo rhysd/actionlint:1.7.12 -color=false
  - name: "L'action composite préparer-python existe"
    run: |-
      grep -c 'using: composite' .github/actions/preparer-python/action.yml
    expect:
      equals: "1"
  - name: "tests.yml est un workflow réutilisable"
    run: |-
      grep -c 'workflow_call:' .github/workflows/tests.yml
    expect:
      equals: "1"
  - name: "ci.yml l'appelle depuis la matrice"
    run: |-
      grep -c 'uses: ./.github/workflows/tests.yml' .github/workflows/ci.yml
    expect:
      equals: "1"
hints:
  - "Dans une action composite, chaque step run: doit avoir shell: bash."
  - "Un job qui appelle un workflow réutilisable n'a ni runs-on ni steps : uses et with seulement."
---

**L'action composite** : `.github/actions/preparer-python/action.yml`

```yaml
name: Préparer Python
description: Installe Python et les outils de développement de Mémo, avec le cache pip
inputs:
  python-version:
    description: Version de Python
    default: "3.13"
runs:
  using: composite
  steps:
    - uses: actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0
      with:
        python-version: ${{ inputs.python-version }}
        cache: pip
        cache-dependency-path: requirements-dev.txt
    - name: Outils de développement
      shell: bash
      run: pip install -r requirements-dev.txt
```

**Le workflow réutilisable** : `.github/workflows/tests.yml`

```yaml
name: Tests (réutilisable)

on:
  workflow_call:
    inputs:
      python-version:
        description: Version de Python à tester
        type: string
        required: true

permissions:
  contents: read

jobs:
  unittest:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
      - uses: ./.github/actions/preparer-python
        with:
          python-version: ${{ inputs.python-version }}
      - name: Tests unitaires (Python ${{ inputs.python-version }})
        run: python -m unittest discover -s tests -v
```

**Le workflow principal**, qui utilise les deux : `.github/workflows/ci.yml`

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
      - uses: ./.github/actions/preparer-python
      - name: Ruff
        run: ruff check .

  tests:
    strategy:
      fail-fast: false
      matrix:
        python-version: ["3.12", "3.13"]
    uses: ./.github/workflows/tests.yml
    with:
      python-version: ${{ matrix.python-version }}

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
mkdir -p .github/actions/preparer-python
nano .github/actions/preparer-python/action.yml
nano .github/workflows/tests.yml
nano .github/workflows/ci.yml
docker run --rm -v "$PWD:/repo" -w /repo rhysd/actionlint:1.7.12 -color=false && echo "actionlint : rien à signaler"
git add .github && git commit -m "CI : action composite et workflow de tests réutilisable"
```
