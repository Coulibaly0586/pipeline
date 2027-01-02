---
title: À qui confier ce travail ?
points: 30
checks:
  - name: "metiers/affectation.csv confie chaque demande à un métier différent"
    run: |-
      python3 - <<'PY'
      import csv
      r = {x["id"]: x["metier"] for x in csv.DictReader(open("metiers/affectation.csv", encoding="utf-8"))}
      print(len(r), len(set(r.values())))
      PY
    expect:
      equals: "8 8"
  - name: "Les huit demandes sont arrivées au bon bureau"
    run: |-
      python3 - <<'PY'
      import csv
      bon = dict(D1="analyste_soc", D2="pentester", D3="auditeur", D4="repondant_incident", D5="architecte", D6="devsecops", D7="rssi", D8="dpo")
      r = {x["id"]: x["metier"] for x in csv.DictReader(open("metiers/affectation.csv", encoding="utf-8"))}
      faux = [d for d in bon if r.get(d) != bon[d]]
      print("bien réparties" if not faux else "à revoir : " + " ".join(faux))
      PY
    expect:
      equals: "bien réparties"
hints:
  - "L'analyste trie et qualifie une alerte ; le répondant agit quand l'incident est confirmé."
  - "Vérifier la conformité à une norme est un travail d'auditeur. Porter le budget devant la direction est celui du RSSI."
---

L'incident a réveillé tout le monde, et huit demandes arrivent le même jour :

```bash
cd ~/cyber-akwaba && mkdir -p metiers
column -s, -t demandes.csv
```

**À toi** : confie chacune au bon métier dans `metiers/affectation.csv`. Chaque métier sert une fois :

`analyste_soc` · `repondant_incident` · `pentester` · `auditeur` · `architecte` · `devsecops` · `rssi` · `dpo`

```text
id,metier
D1,…
```

Dans une petite structure, une ou deux personnes portent plusieurs de ces casquettes. Connaître les rôles sert alors à savoir **laquelle** on porte : on n'audite pas honnêtement son propre travail.
