---
title: La revue, et le compte rendu
points: 25
checks:
  - name: "acces/revue.txt contient l'écart que ton outil a trouvé"
    run: |-
      tr -d '\\r' < acces/revue.txt | grep -cx 'mariam,admin-dossiers'
    expect:
      equals: "1"
  - name: "acces/journal.jsonl garde une élévation complète : approuvée, motivée, puis retirée"
    run: |-
      python3 - <<'PY'
      import json
      e = [json.loads(x) for x in open("acces/journal.jsonl", encoding="utf-8") if x.strip()]
      debut = next((i for i, x in enumerate(e) if x["action"] == "elever"), None)
      if debut is None: print("aucune élévation")
      else: print(bool(e[debut].get("approbateur")) and len(e[debut].get("motif", "")) >= 10, any(x["action"] == "expirer" and x["compte"] == e[debut]["compte"] for x in e[debut:]))
      PY
    expect:
      equals: "True True"
  - name: "acces/rapport.md a ses quatre parties, et parle de Mariam et des cinq minutes"
    run: |-
      python3 - <<'PY'
      import re
      t = open("acces/rapport.md", encoding="utf-8").read()
      titres = re.findall(r"^## (.+)$", t, flags=re.M)
      print(titres == ["En bref", "Constats", "Décisions proposées", "Limites"], all(len(p.split()) >= 20 for p in re.split(r"^## .*$", t, flags=re.M)[1:]), "Mariam" in t, bool(re.search(r"cinq minutes|5 minutes", t)))
      PY
    expect:
      equals: "True True True True"
hints:
  - "Élévation d'essai : elever awa mariam 1 \"…\", attends une minute, puis expirer."
  - "Limites : que peut encore faire quelqu'un dont on vient de fermer le compte, et pendant combien de temps ?"
---

Joue une élévation du début à la fin, puis la revue :

```bash
cd ~/identites-akwaba
./enligne python acces.py elever awa mariam 1 "ticket 118 : dossier en double"
./enligne python acces.py revue
sleep 61
./enligne python acces.py expirer
./enligne python acces.py revue | tee acces/revue.txt
```

La revue signale Mariam : son droit d'administration est **permanent**, contre ta politique. Ne le retire pas dans le laboratoire (le chapitre 5 s'en sert) : propose la correction dans ton rapport.

**À toi** : `acces/rapport.md`, une page pour la direction, qui n'est pas technique :

- `## En bref` : la situation en trois phrases ;
- `## Constats` : ce que la revue a trouvé, et le risque concret ;
- `## Décisions proposées` : qui fait quoi, et pour quand ;
- `## Limites` : ce que l'outil ne couvre pas, dont les cinq minutes de vie d'un jeton.

Quand tu as fini :

```text
docker compose down
```
