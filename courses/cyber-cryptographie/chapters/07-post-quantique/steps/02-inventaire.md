---
title: Par où commencer la migration ?
points: 40
checks:
  - name: "postquantique/migration.csv tranche les huit usages"
    run: |-
      tail -n +2 postquantique/migration.csv | cut -d, -f1 | sort | xargs
    expect:
      equals: "U1 U2 U3 U4 U5 U6 U7 U8"
  - name: "Les décisions suivent la règle : rôle, puis durée du secret"
    run: |-
      python3 - <<'PY'
      import csv
      def regle(u):
          if u["role"] in ("chiffrement_symetrique", "hachage"):
              return "garder"
          return "migrer_vite" if u["role"] == "echange_de_cle" and int(u["secret_pendant_ans"]) >= 10 else "migrer"
      r = {x["id"]: x["decision"] for x in csv.DictReader(open("postquantique/migration.csv", encoding="utf-8"))}
      faux = [u["id"] for u in csv.DictReader(open("donnees/usages.csv", encoding="utf-8")) if r.get(u["id"]) != regle(u)]
      print("juste" if not faux else "à revoir : " + " ".join(faux))
      PY
    expect:
      equals: "juste"
  - name: "postquantique/note.md explique la priorité à la direction, en 40 à 200 mots, sans nom d'algorithme"
    run: |-
      python3 - <<'PY'
      import re
      t = open("postquantique/note.md", encoding="utf-8").read()
      sigles = sorted(set(re.findall(r"ML-KEM|ML-DSA|X25519|ECDH|RSA|AES|SHA|Ed25519|Shor", t)))
      print("longueur ok" if 40 <= len(t.split()) <= 200 else f"{len(t.split())} mots", "| clair" if not sigles else f"| à reformuler : {sigles}")
      PY
    expect:
      equals: "longueur ok | clair"
hints:
  - "D'abord le rôle : symétrique et hachage tiennent. Ensuite seulement la durée."
  - "Une signature de connexion protège l'instant présent : elle migre, mais pas en premier."
---

Voici où la clinique utilise de la cryptographie :

```bash
cd ~/crypto-akwaba
column -s, -t donnees/usages.csv
```

**À toi** : décide pour chaque usage, dans `postquantique/migration.csv` :

- `garder` : l'algorithme tient face au quantique ;
- `migrer_vite` : un échange de clé cassable protège un secret qui doit tenir **10 ans ou plus** ;
- `migrer` : il faudra le remplacer, au rythme des mises à jour.

```text
id,decision
U1,…
```

Puis écris `postquantique/note.md` pour la directrice : pourquoi agir maintenant sur **deux** usages alors que la machine n'existe pas, et pourquoi ne pas paniquer pour les autres. Elle ne connaît aucun algorithme, et n'en a pas besoin pour décider.

> Méfie-toi des produits « résistants au quantique » vendus avec un algorithme maison. La règle du chapitre 1 n'a pas changé : des standards publics, des bibliothèques reconnues.
