---
title: ruff, sans aucune remarque
points: 25
checks:
  - name: "ruff 0.8.4, figé dans requirements-dev.txt"
    run: |-
      grep -cx 'ruff==0.8.4' requirements-dev.txt; .venv/bin/ruff --version
    expect:
      matches: '^1\nruff 0\.8\.4$'
  - name: "ruff check ne trouve rien, dans le code comme dans les tests"
    run: |-
      .venv/bin/ruff check memoctl.py exporteur.py tests/ && echo propre
    expect:
      contains: "propre"
  - name: "requirements.txt et pyproject.toml déclarent les mêmes versions"
    run: |-
      .venv/bin/python -c "import tomllib; p = set(tomllib.load(open('pyproject.toml', 'rb'))['project']['dependencies']); r = {l.strip() for l in open('requirements.txt') if l.strip() and not l.startswith('#')}; print('cohérent' if {'requests==2.32.3', 'PyYAML==6.0.2'} <= p and {'requests==2.32.3', 'PyYAML==6.0.2'} <= r else f'pyproject {sorted(p)} / requirements {sorted(r)}')"
    expect:
      equals: "cohérent"
hints:
  - "ruff check --fix corrige tout seul une partie des remarques (imports inutilisés, par exemple)."
  - "ruff explique chaque règle : ruff rule F401"
---

Dernière étape avant de livrer :

- ajoute `ruff==0.8.4` à `requirements-dev.txt`, installe-le ;
- `ruff check` ne doit rien trouver dans `memoctl.py`, `exporteur.py` et `tests/` ;
- `requirements.txt` et `pyproject.toml` déclarent les mêmes versions de `requests` et de `PyYAML`.

```bash
cd ~/memo-py
echo 'ruff==0.8.4' >> requirements-dev.txt
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/ruff check .
```

✔️ **Fin du cours.** Une fois les sept chapitres validés, le certificat « Python pour le DevOps » s'ajoute à ton profil.
