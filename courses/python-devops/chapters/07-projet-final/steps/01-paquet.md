---
title: Un paquet installable
points: 30
checks:
  - name: "pyproject.toml déclare le projet memoctl et sa commande"
    run: |-
      .venv/bin/python -c "import tomllib; p = tomllib.load(open('pyproject.toml', 'rb')); print(p['project']['name'], p['project']['scripts']['memoctl'])"
    expect:
      equals: "memoctl memoctl:main"
  - name: "memoctl est installé dans l'environnement : la commande .venv/bin/memoctl marche"
    run: |-
      .venv/bin/memoctl etat | grep -cE '^Mémo : ok, [0-9]+ notes$'
    expect:
      equals: "1"
  - name: "Lancée depuis un autre dossier, la commande marche aussi"
    run: |-
      cd / && "$HOME/memo-py/.venv/bin/memoctl" --url http://127.0.0.1:8098 lister --json | python3 -c "import json, sys; print(type(json.load(sys.stdin)).__name__)"
    expect:
      equals: "list"
hints:
  - "pip install -e . lit pyproject.toml et crée .venv/bin/memoctl."
  - "[tool.setuptools] py-modules = [\"memoctl\"] : le projet est un seul module, memoctl.py."
---

Fais de memoctl un paquet installable :

- un `pyproject.toml` (projet `memoctl`, ses dépendances, la commande `memoctl` qui appelle `memoctl:main`) ;
- installé dans l'environnement avec `pip install -e .`.

```bash
cd ~/memo-py
.venv/bin/pip install -e .
.venv/bin/memoctl --help
.venv/bin/memoctl etat
```
