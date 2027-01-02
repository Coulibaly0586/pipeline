---
title: La conception
points: 25
checks:
  - name: "echange/menaces.csv associe une protection à chaque menace"
    run: |-
      python3 - <<'PY'
      import csv
      bon = {"lecture": "chiffrement", "usurpation": "signature", "rejeu": "numero", "detournement": "destinataire"}
      r = {x["menace"]: x["protection"] for x in csv.DictReader(open("echange/menaces.csv", encoding="utf-8"))}
      print("juste" if r == bon else "à revoir : " + ", ".join(k for k in bon if r.get(k) != bon[k]))
      PY
    expect:
      equals: "juste"
  - name: "echange/conception.md a ses quatre parties, toutes remplies"
    run: |-
      python3 - <<'PY'
      import re
      t = open("echange/conception.md", encoding="utf-8").read()
      titres = re.findall(r"^## (.+)$", t, flags=re.M)
      print(titres == ["Ce que l'on protège", "Contre qui", "Comment", "Ce qui n'est pas couvert"], all(len(p.split()) >= 20 for p in re.split(r"^## .*$", t, flags=re.M)[1:]))
      PY
    expect:
      equals: "True True"
hints:
  - "detournement : un colis signé pour Lagune, présenté à quelqu'un d'autre."
  - "Ce qui n'est pas couvert : la théorie en donne quatre exemples. Choisis ceux qui comptent pour la clinique, et dis pourquoi."
---

Écris la conception **avant** le code : c'est là que se décident les erreurs les plus chères.

```bash
cd ~/crypto-akwaba && mkdir -p echange
```

**À toi** :

1. `echange/menaces.csv`, avec l'en-tête `menace,protection`. Les menaces : `lecture`, `usurpation`, `rejeu`, `detournement`. Les protections, une par menace : `chiffrement`, `signature`, `numero`, `destinataire` ;
2. `echange/conception.md`, dans cet ordre : `## Ce que l'on protège`, `## Contre qui`, `## Comment` (le contenu exact du colis, et l'ordre des opérations à l'envoi puis à la réception), `## Ce qui n'est pas couvert`.
