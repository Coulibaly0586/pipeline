---
title: La politique
points: 25
checks:
  - name: "acces/matrice.csv donne un rôle aux trois métiers, et aucun droit d'administration permanent"
    run: |-
      python3 - <<'PY'
      import csv
      r = {(x["fonction"], x["role"]) for x in csv.DictReader(open("acces/matrice.csv", encoding="utf-8"))}
      print("juste" if r == {("medecin", "medecin"), ("accueil", "accueil"), ("pharmacien", "pharmacien")} else "à revoir : " + str(sorted(r)))
      PY
    expect:
      equals: "juste"
  - name: "acces/personnel.csv liste les quatre employés présents"
    run: |-
      python3 - <<'PY'
      import csv
      r = {x["compte"]: (x["fonction"], x["statut"]) for x in csv.DictReader(open("acces/personnel.csv", encoding="utf-8"))}
      print("juste" if r == {"awa": ("medecin", "present"), "koffi": ("accueil", "present"), "serge": ("pharmacien", "present"), "mariam": ("informatique", "present")} else r)
      PY
    expect:
      equals: "juste"
  - name: "acces/politique.md a ses cinq parties, toutes remplies"
    run: |-
      python3 - <<'PY'
      import re
      t = open("acces/politique.md", encoding="utf-8").read()
      titres = re.findall(r"^## (.+)$", t, flags=re.M)
      print(titres == ["Arrivée", "Changement de poste", "Départ", "Droits temporaires", "Compte de secours"], all(len(p.split()) >= 20 for p in re.split(r"^## .*$", t, flags=re.M)[1:]))
      PY
    expect:
      equals: "True True"
hints:
  - "L'informatique n'apparaît pas dans la matrice : son droit d'administration se demande, il n'est pas permanent."
  - "Pour chaque partie, réponds à : qui demande, qui approuve, sous quel délai, et quelle trace ?"
---

```bash
cd ~/identites-akwaba && mkdir -p acces
docker compose up -d --wait keycloak
```

**À toi**, avant tout code :

1. `acces/matrice.csv`, en-tête `fonction,role` : les rôles **permanents** des fonctions `medecin`, `accueil` et `pharmacien`. Le rôle `admin-dossiers` n'est donné à personne de façon permanente ;
2. `acces/personnel.csv`, en-tête `compte,nom,fonction,statut` : Awa Koné (médecin), Koffi Yao (accueil), Serge Kouamé (pharmacien) et Mariam Traoré (informatique), tous `present` ;
3. `acces/politique.md`, une à deux pages, dans cet ordre : `## Arrivée`, `## Changement de poste`, `## Départ`, `## Droits temporaires`, `## Compte de secours`.
