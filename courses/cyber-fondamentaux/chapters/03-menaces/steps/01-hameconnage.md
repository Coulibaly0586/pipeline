---
title: Six courriels à trier
points: 40
checks:
  - name: "analyse/courriels.csv donne un verdict et un indice pour les six courriels"
    run: |-
      python3 - <<'PY'
      import csv
      r = list(csv.DictReader(open("analyse/courriels.csv", encoding="utf-8")))
      print(sorted(x["courriel"] for x in r), all(x["verdict"] in ("legitime", "hameconnage") and len(x["indice"]) >= 15 for x in r))
      PY
    expect:
      equals: "['1', '2', '3', '4', '5', '6'] True"
  - name: "Aucun hameçonnage n'est passé entre les mailles"
    run: |-
      python3 - <<'PY'
      import csv
      v = {x["courriel"]: x["verdict"] for x in csv.DictReader(open("analyse/courriels.csv", encoding="utf-8"))}
      rates = sum(v.get(c) != "hameconnage" for c in ("2", "3", "5"))
      print("tous trouvés" if not rates else f"{rates} hameçonnage(s) jugé(s) légitime(s)")
      PY
    expect:
      equals: "tous trouvés"
  - name: "Aucun message légitime n'a été accusé à tort"
    run: |-
      python3 - <<'PY'
      import csv
      v = {x["courriel"]: x["verdict"] for x in csv.DictReader(open("analyse/courriels.csv", encoding="utf-8"))}
      faux = sum(v.get(c) != "legitime" for c in ("1", "4", "6"))
      print("aucune fausse alerte" if not faux else f"{faux} message(s) légitime(s) accusé(s)")
      PY
    expect:
      equals: "aucune fausse alerte"
hints:
  - "Trois « pass » ne veulent pas dire honnête. Compare le domaine de l'expéditeur à celui de la clinique, clinique-akwaba.example, lettre par lettre."
  - "Pose la question : que me demande-t-on de faire ? Donner un mot de passe, payer en secret, ouvrir un programme… ou rien ?"
  - "L'en-tête Reply-To dit où part ta réponse. Est-ce bien l'adresse de l'expéditeur ?"
---

L'attaquant est entré par un mot de passe deviné. Le prochain essaiera peut-être l'accueil. Voici six courriels reçus ce lundi :

```bash
cd ~/cyber-akwaba && mkdir -p analyse
cat courriels/2.eml
grep -H -E '^(From|Reply-To|Authentication-Results)' courriels/*.eml
```

Ces fichiers sont du texte : les afficher ne présente aucun risque. Les domaines en `.example` sont réservés aux exemples, et n'existent pas.

**À toi** : lis les six, puis remplis `analyse/courriels.csv`. Le verdict vaut `legitime` ou `hameconnage` (sans accent ni cédille), et l'indice dit **ce qui t'a décidé**, entre guillemets s'il contient une virgule :

```text
courriel,verdict,indice
1,…,"…"
```

Il y a deux façons d'échouer : laisser passer un piège, et crier au loup. Un filtre qui bloque les vrais résultats du laboratoire sera vite désactivé par ceux qui en ont besoin.
