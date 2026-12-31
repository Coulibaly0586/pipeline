---
title: Lister, pour les humains et pour les machines
points: 40
checks:
  - name: "lister --limite 2 : les textes des 2 dernières notes, un par ligne"
    run: |-
      attendu=$(curl -s http://127.0.0.1:8098/notes | python3 -c "import json, sys; [print(n['texte']) for n in json.load(sys.stdin)[-2:]]"); obtenu=$(.venv/bin/python memoctl.py lister --limite 2); [ "$attendu" = "$obtenu" ] && echo juste || echo "obtenu : $obtenu"
    expect:
      equals: "juste"
  - name: "lister --json : exactement les notes de Mémo, en JSON"
    run: |-
      .venv/bin/python memoctl.py lister --json | python3 -c "import json, sys, urllib.request; print(json.load(sys.stdin) == json.load(urllib.request.urlopen('http://127.0.0.1:8098/notes')))"
    expect:
      equals: "True"
  - name: "--limite trois est refusé par argparse (code 2)"
    run: |-
      .venv/bin/python memoctl.py lister --limite trois > /dev/null 2>&1; echo "code=$?"
    expect:
      equals: "code=2"
  - name: "--url l'emporte sur MEMO_URL"
    run: |-
      MEMO_URL=http://127.0.0.1:9 .venv/bin/python memoctl.py --url http://127.0.0.1:8098 etat | grep -c '^Mémo : ok'
    expect:
      equals: "1"
hints:
  - "notes[-limite:] donne les dernières ; sans --limite, toutes."
  - "json.dumps(notes, ensure_ascii=False, indent=2) pour garder les accents lisibles."
  - "L'option --url se déclare sur le parseur principal : elle se place AVANT la sous-commande."
---

Ajoute la sous-commande `lister` :

- sans option : le texte de chaque note, une par ligne ;
- `--limite N` : seulement les N dernières ;
- `--json` : la liste des notes, en JSON (toutes les informations, pour les scripts) ;

et l'option globale `--url`, qui l'emporte sur `MEMO_URL`.

```bash
cd ~/memo-py
.venv/bin/python memoctl.py lister
.venv/bin/python memoctl.py lister --limite 2
.venv/bin/python memoctl.py lister --json | python3 -m json.tool | head
.venv/bin/python memoctl.py --url http://127.0.0.1:8098 etat
```
