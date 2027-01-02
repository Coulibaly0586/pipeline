---
title: Rejouer l'attaque, et préparer le déploiement
points: 35
checks:
  - name: "cles-acces/relais.txt montre que le même relais échoue"
    run: |-
      grep -c "RÉSULTAT : l'attaquant reste dehors" cles-acces/relais.txt
    expect:
      equals: "1"
  - name: "cles-acces/choix.csv attribue le bon type de clé à chaque compte"
    run: |-
      python3 - <<'PY'
      import csv
      bon = {"awa": "synchronisee", "koffi": "synchronisee", "serge": "synchronisee", "mariam": "liee"}
      r = {x["compte"]: x["type"] for x in csv.DictReader(open("cles-acces/choix.csv", encoding="utf-8"))}
      print("juste" if r == bon else "à revoir : " + ", ".join(sorted(k for k in bon.keys() | r.keys() if r.get(k) != bon.get(k))))
      PY
    expect:
      equals: "juste"
  - name: "cles-acces/secours.md décrit un secours complet"
    run: |-
      python3 - <<'PY'
      import re
      t = open("cles-acces/secours.md", encoding="utf-8").read()
      titres = re.findall(r"^## (.+)$", t, flags=re.M)
      print(titres == ["Prévenir la perte", "Vérifier la personne", "Après la réinitialisation"], all(len(p.split()) >= 20 for p in re.split(r"^## .*$", t, flags=re.M)[1:]))
      PY
    expect:
      equals: "True True"
hints:
  - "mariam administre les dossiers : sa clé ne doit pas dépendre d'un compte personnel en ligne."
  - "Après la réinitialisation : prévenir la personne par un autre canal, couper les sessions, noter qui a fait quoi."
---

La même attaque qu'au chapitre 2, contre **ton** serveur :

```bash
cd ~/identites-akwaba && mkdir -p cles-acces
./labo python outils/relais.py passkey | tee cles-acces/relais.txt
```

**À toi** :

1. `cles-acces/choix.csv`, en-tête `compte,type`, avec `synchronisee` ou `liee` pour `awa` (médecin), `koffi` (accueil), `serge` (pharmacien) et `mariam` (administratrice) ;
2. `cles-acces/secours.md`, avec ces trois titres : `## Prévenir la perte`, `## Vérifier la personne`, `## Après la réinitialisation`.
