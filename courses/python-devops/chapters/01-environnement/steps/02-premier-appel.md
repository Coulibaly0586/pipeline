---
title: Le premier appel à l'API
points: 40
checks:
  - name: "memoctl.py affiche le statut et le nombre de notes"
    run: |-
      reel=$(curl -s http://127.0.0.1:8098/notes | python3 -c "import json, sys; print(len(json.load(sys.stdin)))"); .venv/bin/python memoctl.py | grep -cx "Mémo : ok, $reel notes"
    expect:
      equals: "1"
  - name: "Il utilise requests, avec un délai maximum (timeout)"
    run: |-
      grep -c 'import requests' memoctl.py; grep -cE 'timeout *=' memoctl.py
    expect:
      matches: '^1\n[1-9]'
  - name: "Une adresse qui ne répond jamais : pas d'attente infinie"
    run: |-
      timeout 60 env MEMO_URL=http://10.255.255.1:8098 .venv/bin/python memoctl.py > /dev/null 2>&1; code=$?; [ "$code" -ne 124 ] && echo "rend la main" || echo "bloqué plus de 60 s"
    expect:
      equals: "rend la main"
hints:
  - "L'adresse : os.environ.get(\"MEMO_URL\", \"http://127.0.0.1:8098\")"
  - "len(reponse.json()) donne le nombre de notes."
  - "10.255.255.1 ne répond jamais : sans timeout, requests attend indéfiniment."
---

Ajoute quelques notes :

```bash
for note in "Relancer le devis" "Réunion jeudi" "Commander du café"; do
  curl -s -o /dev/null -X POST -d "{\"texte\": \"$note\"}" http://127.0.0.1:8098/notes
done
```

Écris `~/memo-py/memoctl.py`, qui affiche **exactement** une ligne de cette forme :

```text
Mémo : ok, 3 notes
```

- l'adresse vient de la variable `MEMO_URL`, avec `http://127.0.0.1:8098` par défaut ;
- le statut vient de `GET /sante`, le nombre de notes de `GET /notes` ;
- chaque appel a un `timeout` (5 secondes).

```bash
cd ~/memo-py
.venv/bin/python memoctl.py
```
