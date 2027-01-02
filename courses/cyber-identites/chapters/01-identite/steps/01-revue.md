---
title: Comparer les comptes et le personnel
points: 45
checks:
  - name: "L'atelier est construit, et travaille sans réseau"
    run: |-
      ./labo python -c "
      import jwt, socket
      try: socket.create_connection(('1.1.1.1', 443), 3); print('réseau ouvert')
      except OSError: print('isolé, PyJWT', jwt.__version__)"
    expect:
      equals: "isolé, PyJWT 2.16.0"
  - name: "revue.py trouve les dix anomalies, sans en inventer"
    run: |-
      python3 - <<'PY'
      import csv
      attendu = {("accueil", "partage"), ("adjoua", "orphelin"), ("nadege", "excessif"), ("serge", "cumul"), ("serge", "excessif"), ("stagiaire2025", "dormant"),
                 ("stagiaire2025", "orphelin"), ("svc-ancien-labo", "dormant"), ("svc-ancien-labo", "orphelin"), ("yves", "dormant")}
      vu = {(x["compte"], x["anomalie"]) for x in csv.DictReader(open("revue/anomalies.csv", encoding="utf-8"))}
      print("juste" if vu == attendu else f"{len(attendu - vu)} oubliée(s), {len(vu - attendu)} en trop")
      PY
    expect:
      equals: "juste"
  - name: "Le programme lit vraiment les données : un départ de plus est détecté"
    run: |-
      t=$(mktemp -d -p .); trap 'rm -rf "$t"' EXIT
      cp -r revue.py donnees "$t/"; mkdir "$t/revue"
      sed -i 's/^\(A009,.*\),present,$/\1,parti,2026-12-31/' "$t/donnees/personnel.csv"
      ./labo sh -c "cd $t && python revue.py > /dev/null" && grep -c '^paul,orphelin$' "$t/revue/anomalies.csv"
    expect:
      equals: "1"
hints:
  - "./labo: Permission denied : chmod +x labo enligne."
  - "« Unable to find image identites-akwaba » : docker build -t identites-akwaba ."
  - "Orphelin : personne is None (matricule inconnu ou vide), ou personne[\"statut\"] != \"present\"."
  - "Cumul : INCOMPATIBLES <= roles est vrai si les deux rôles sont dans l'ensemble. Excessif : compare chaque couple (fonction, rôle) à matrice, seulement si personne existe."
---

Il te faut un terminal Linux (ou WSL), Docker avec environ 2 Go de mémoire libre, et les cours **Fondamentaux de la cybersécurité** et **Cryptographie appliquée**.

```bash
mkdir -p ~/identites-akwaba && cd ~/identites-akwaba
git clone --depth 1 --filter=blob:none --sparse https://github.com/Coulibaly0586/pipeline.git /tmp/pipeline
git -C /tmp/pipeline sparse-checkout set projets/identites-akwaba
cp -r /tmp/pipeline/projets/identites-akwaba/. . && rm -rf /tmp/pipeline
cat README.md
```

```bash
cd ~/identites-akwaba && mkdir -p revue
docker build -t identites-akwaba .
head -n 4 donnees/personnel.csv donnees/comptes.csv donnees/matrice.csv
```

`personnel.csv` vient des ressources humaines, `comptes.csv` de l'application, et `matrice.csv` dit quels rôles vont avec quelle fonction. À la main, c'est faisable pour treize comptes. Pas pour mille.

**À toi** : crée `revue.py`, et complète les quatre règles.

```python
"""Compare les comptes de l'application avec le personnel, et signale ce qui n'a pas de raison d'exister."""
import csv
from datetime import date

AUJOURDHUI = date(2027, 1, 2)         # la date de la revue, fixée pour que chacun trouve le même résultat
DORMANT = 90                          # jours sans connexion
INCOMPATIBLES = {"medecin", "pharmacien"}          # celui qui prescrit ne délivre pas


def lire(fichier):
    with open(f"donnees/{fichier}.csv", encoding="utf-8") as f:
        return list(csv.DictReader(f))


personnel = {p["matricule"]: p for p in lire("personnel")}
matrice = {(x["fonction"], x["role"]) for x in lire("matrice")}
anomalies = []
for c in lire("comptes"):
    if c["actif"] != "oui":
        continue
    roles = set(c["roles"].split(";"))
    personne = personnel.get(c["matricule"])
    if c["type"] == "partage":
        anomalies.append((c["compte"], "partage"))
    # à toi : sans personne connue ET présente derrière lui, le compte est « orphelin »
    # à toi : plus de DORMANT jours depuis derniere_connexion : « dormant »
    # à toi : les deux rôles incompatibles réunis : « cumul »
    # à toi : un rôle que la matrice ne prévoit pas pour la fonction de la personne : « excessif »

with open("revue/anomalies.csv", "w", encoding="utf-8", newline="\n") as f:
    f.write("compte,anomalie\n" + "".join(f"{c},{a}\n" for c, a in sorted(anomalies)))
print(len(anomalies), "anomalies")
```

```bash
cd ~/identites-akwaba
./labo python revue.py && cat revue/anomalies.csv
```
