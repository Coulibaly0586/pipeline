---
title: Des sous-commandes
points: 40
checks:
  - name: "L'aide cite les sous-commandes etat, ajouter et lister (code 0)"
    run: |-
      sortie=$(.venv/bin/python memoctl.py --help); code=$?; n=0; for c in etat ajouter lister; do grep -qw "$c" <<< "$sortie" && n=$((n + 1)); done; echo "code=$code citées=$n"
    expect:
      equals: "code=0 citées=3"
  - name: "Sans sous-commande : l'état, comme au chapitre 1"
    run: |-
      .venv/bin/python memoctl.py | grep -cE '^Mémo : ok, [0-9]+ notes$'
    expect:
      equals: "1"
  - name: "etat donne la même ligne"
    run: |-
      .venv/bin/python memoctl.py etat | grep -cE '^Mémo : ok, [0-9]+ notes$'
    expect:
      equals: "1"
  - name: "ajouter \"texte\" : la note arrive intacte, guillemets et accents compris"
    run: |-
      texte="Il a dit \"été\" à $(date +%s)"; .venv/bin/python memoctl.py ajouter "$texte" > /dev/null 2>&1; curl -s http://127.0.0.1:8098/notes | python3 -c "import json, sys; print('présente' if sys.argv[1] in [n['texte'] for n in json.load(sys.stdin)] else 'absente')" "$texte"
    expect:
      equals: "présente"
  - name: "Une sous-commande inconnue est refusée avec le code 2"
    run: |-
      .venv/bin/python memoctl.py nimporte-quoi > /dev/null 2>&1; echo "code=$?"
    expect:
      equals: "code=2"
hints:
  - "parseur.add_subparsers(dest=\"commande\") : args.commande vaut None sans sous-commande."
  - "requests.post(url, json={\"texte\": texte}, timeout=5) : requests fabrique un JSON valide, guillemets compris."
---

Transforme `memoctl.py` en vraie ligne de commande, avec `argparse` :

| Commande | Effet |
|---|---|
| `memoctl.py` ou `memoctl.py etat` | la ligne `Mémo : ok, N notes` du chapitre 1 |
| `memoctl.py ajouter "texte"` | ajoute une note, et affiche « note ajoutée » |
| `memoctl.py lister` | (étape suivante) |

Range le code en fonctions (`etat`, `ajouter`…), avec un `main(argv=None)` qui **renvoie** le code de sortie.

```bash
cd ~/memo-py
.venv/bin/python memoctl.py --help
.venv/bin/python memoctl.py ajouter 'Une note avec des "guillemets"'
.venv/bin/python memoctl.py etat
.venv/bin/python memoctl.py nimporte-quoi; echo "code : $?"
```
