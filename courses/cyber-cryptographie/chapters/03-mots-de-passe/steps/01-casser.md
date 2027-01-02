---
title: Quinze comptes, une seconde
points: 35
checks:
  - name: "fuite/trouves.csv contient au moins 12 mots de passe, tous exacts"
    run: |-
      python3 - <<'PY'
      import csv, hashlib
      fuite = {x["compte"]: x["md5"] for x in csv.DictReader(open("fuite/comptes.csv"))}
      r = list(csv.DictReader(open("fuite/trouves.csv")))
      print(len({x["compte"] for x in r}) >= 12, all(hashlib.md5(x["mot_de_passe"].encode()).hexdigest() == fuite[x["compte"]] for x in r))
      PY
    expect:
      equals: "True True"
  - name: "Les deux comptes au même mot de passe sont repérés dans fuite/jumeaux.txt"
    run: |-
      j=$(tail -n +2 fuite/comptes.csv | cut -d, -f2 | sort | uniq -d); [ "$(grep "$j" fuite/comptes.csv | cut -d, -f1 | xargs)" = "$(tr -s ' ,' '\n' < fuite/jumeaux.txt | sort | xargs)" ] && echo "les deux bons" || echo "à revoir"
    expect:
      equals: "les deux bons"
hints:
  - "for annee in range(2020, 2028): yield f\"{mot}{annee}\""
  - "Une même empreinte sur deux lignes : cut -d, -f2 fuite/comptes.csv | sort | uniq -d, puis grep."
---

> Cette attaque se fait **sur une fuite inventée**. Essayer un mot de passe trouvé sur le compte d'une vraie personne est un délit, même si tu ne fais « que vérifier ».

L'ancien logiciel de la clinique stockait les mots de passe en MD5, sans sel. Le fichier a fui :

```bash
cd ~/crypto-akwaba
head -n 5 fuite/comptes.csv
wc -l fuite/mots.txt
```

Avant toute attaque, regarde : deux agents ont **exactement** la même empreinte. Trouve lesquels, et note leurs noms dans `fuite/jumeaux.txt`. Tu sais déjà qu'ils partagent un mot de passe, sans le connaître.

Complète ensuite `casser.py`. La liste de mots ne suffit pas : beaucoup de gens ajoutent une année.

```python
"""Attaque par dictionnaire sur la fuite (le labo, et rien d'autre)."""
import csv
import hashlib

comptes = {ligne["compte"]: ligne["md5"] for ligne in csv.DictReader(open("fuite/comptes.csv"))}
mots = open("fuite/mots.txt").read().split()


def candidats():
    for mot in mots:
        yield mot
        # à toi : propose aussi le mot suivi de chaque année, de 2020 à 2027


table = {hashlib.md5(c.encode()).hexdigest(): c for c in candidats()}      # calculée une fois, pour tous les comptes
with open("fuite/trouves.csv", "w") as sortie:
    print("compte,mot_de_passe", file=sortie)
    for compte, empreinte in comptes.items():
        if empreinte in table:
            print(f"{compte},{table[empreinte]}", file=sortie)
```

```bash
cd ~/crypto-akwaba
time ./labo python casser.py
cat fuite/trouves.csv
```

Douze sur quinze, en un clin d'œil, avec une centaine de mots. Les vraies listes en contiennent des milliards. Regarde les trois qui résistent : ils sont longs, et aucun n'est un mot suivi d'une année.
