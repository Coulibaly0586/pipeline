---
title: Des tests avec pytest
points: 45
checks:
  - name: "Les tests passent, sans le vrai Mémo (MEMO_URL vers un port fermé)"
    run: |-
      MEMO_URL=http://127.0.0.1:9 .venv/bin/python -m pytest -q tests/ 2>&1 | tail -n 1
    expect:
      matches: '^[0-9]+ passed'
  - name: "Au moins 6 tests"
    run: |-
      .venv/bin/python -m pytest --collect-only -q tests/ 2> /dev/null | grep -c '::'
    expect:
      gt: 5
  - name: "pytest 8.3.4, figé dans requirements-dev.txt"
    run: |-
      grep -cx 'pytest==8.3.4' requirements-dev.txt; .venv/bin/python -m pytest --version 2>&1 | grep -oE '[0-9]+\.[0-9]+\.[0-9]+'
    expect:
      matches: '^1\n8\.3\.4$'
  - name: "Les tests attrapent une régression : un main() qui renvoie toujours 0 les fait échouer"
    run: |-
      t=$(mktemp -d); cp memoctl.py "$t/"; cp -r tests "$t/"; printf '\n\ndef main(argv=None):\n    return 0\n' >> "$t/memoctl.py"; (cd "$t" && MEMO_URL=http://127.0.0.1:9 "$HOME/memo-py/.venv/bin/python" -m pytest -q -p no:cacheprovider tests/ > /dev/null 2>&1); code=$?; rm -rf "$t"; [ "$code" -ne 0 ] && echo "régression attrapée" || echo "les tests passent même avec un main vide"
    expect:
      equals: "régression attrapée"
hints:
  - "Les tests importent memoctl : lance pytest depuis ~/memo-py (un fichier tests/conftest.py vide aide pytest à trouver le module)."
  - "Remplace la fonction de requête (ou requests.request) avec monkeypatch : aucun test ne doit toucher au réseau."
  - "Teste aussi les erreurs : une RequestException doit donner le code 1, une configuration fausse le code 2."
---

Écris `tests/test_memoctl.py`, au moins **six** tests qui appellent `memoctl.main([...])`, **sans** le vrai Mémo :

- `etat` affiche la bonne ligne (code 0) ;
- `lister --json` renvoie les notes ;
- Mémo injoignable : le code **1** ;
- une configuration sans `url` : le code **2** ;
- une sous-commande inconnue : le code 2 (`pytest.raises(SystemExit)`) ;
- ce que tu veux de plus (la rotation des sauvegardes, avec `tmp_path`, par exemple).

`pytest==8.3.4` va dans `requirements-dev.txt` : les outils de développement ne sont pas des dépendances de l'outil.

```bash
cd ~/memo-py
echo 'pytest==8.3.4' > requirements-dev.txt
.venv/bin/pip install -r requirements-dev.txt
mkdir -p tests && touch tests/conftest.py
.venv/bin/python -m pytest -v tests/
```

Puis casse volontairement `memoctl.py` (fais renvoyer 0 par `main` en cas d'erreur), relance les tests, regarde-les échouer, et répare.
