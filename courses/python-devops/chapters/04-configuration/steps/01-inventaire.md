---
title: L'inventaire des instances
points: 50
checks:
  - name: "PyYAML 6.0.2 est figé dans requirements.txt, et installé"
    run: |-
      grep -cx 'PyYAML==6.0.2' requirements.txt; .venv/bin/python -c "import yaml; print(yaml.__version__)"
    expect:
      matches: '^1\n6\.0\.2$'
  - name: "inventaire --json : l'instance qui répond est ok, avec son vrai nombre de notes ; l'autre est injoignable"
    run: |-
      f=$(mktemp --suffix=.yaml); printf 'instances:\n  - nom: local\n    url: http://127.0.0.1:8098\n  - nom: panne\n    url: http://127.0.0.1:9\n' > "$f"; .venv/bin/python memoctl.py inventaire --config "$f" --json 2> /dev/null | python3 -c "import json, sys, urllib.request; d = {i['nom']: i for i in json.load(sys.stdin)}; n = len(json.load(urllib.request.urlopen('http://127.0.0.1:8098/notes'))); print(d['local']['statut'], d['local']['notes'] == n, d['panne']['statut'])"; rm -f "$f"
    expect:
      equals: "ok True injoignable"
  - name: "Une instance injoignable : code 1 ; toutes en forme : code 0"
    run: |-
      f=$(mktemp --suffix=.yaml); printf 'instances:\n  - nom: local\n    url: http://127.0.0.1:8098\n  - nom: panne\n    url: http://127.0.0.1:9\n' > "$f"; .venv/bin/python memoctl.py inventaire --config "$f" > /dev/null 2>&1; a=$?; printf 'instances:\n  - nom: local\n    url: http://127.0.0.1:8098\n' > "$f"; .venv/bin/python memoctl.py inventaire --config "$f" > /dev/null 2>&1; b=$?; rm -f "$f"; echo "$a $b"
    expect:
      equals: "1 0"
  - name: "Par défaut, il lit instances.yaml"
    run: |-
      test -f instances.yaml && .venv/bin/python memoctl.py inventaire > /dev/null 2>&1; echo "code=$?"
    expect:
      matches: '^code=[01]$'
hints:
  - "Pas de requirements.txt à jour ? Ajoute la ligne, puis .venv/bin/pip install -r requirements.txt"
  - "Pour une instance, réutilise ta fonction de requête : statut ok + nombre de notes, ou injoignable (n'oublie pas les essais : ils ralentissent, c'est normal)."
  - "Le code de sortie : 1 si une seule instance n'est pas ok."
---

Une seule instance de Mémo, c'est rare en entreprise : il y a la recette, la production, les clients. Ajoute la sous-commande `inventaire`, qui les vérifie toutes, à partir d'un fichier YAML :

```yaml
# ~/memo-py/instances.yaml
instances:
  - nom: local
    url: http://127.0.0.1:8098
  - nom: recette
    url: http://127.0.0.1:9
```

- `--config` donne le fichier (par défaut `instances.yaml`) ;
- pour chaque instance : son nom, son statut (`ok` ou `injoignable`) et son nombre de notes ;
- `--json` : la liste des instances (`nom`, `url`, `statut`, `notes`) ;
- le code de sortie : 0 si toutes répondent, 1 sinon.

```bash
cd ~/memo-py
.venv/bin/python memoctl.py inventaire; echo "code : $?"
.venv/bin/python memoctl.py inventaire --json
```
