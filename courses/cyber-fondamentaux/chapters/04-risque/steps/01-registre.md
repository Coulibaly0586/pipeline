---
title: Le registre des risques
points: 40
checks:
  - name: "risques/registre.csv évalue les cinq risques, et la criticité est bien le produit des deux notes"
    run: |-
      python3 - <<'PY'
      import csv
      r = {x["id"]: x for x in csv.DictReader(open("risques/registre.csv", encoding="utf-8"))}
      print(sorted(r), all(1 <= int(x["vraisemblance"]) <= 4 and 1 <= int(x["impact"]) <= 4 and int(x["criticite"]) == int(x["vraisemblance"]) * int(x["impact"]) for x in r.values()))
      PY
    expect:
      equals: "['R1', 'R2', 'R3', 'R4', 'R5'] True"
  - name: "Les notes tiennent compte des faits : R1 est déjà arrivé, R5 n'est qu'une gêne"
    run: |-
      python3 - <<'PY'
      import csv
      r = {x["id"]: x for x in csv.DictReader(open("risques/registre.csv", encoding="utf-8"))}
      print(r["R1"]["vraisemblance"], int(r["R1"]["impact"]) >= 3, r["R5"]["impact"])
      PY
    expect:
      equals: "4 True 1"
  - name: "Chaque risque a un traitement justifié, et aucun risque de 9 ou plus n'est simplement accepté"
    run: |-
      python3 - <<'PY'
      import csv
      r = list(csv.DictReader(open("risques/registre.csv", encoding="utf-8")))
      choix = {"reduire", "transferer", "eviter", "accepter"}
      print(all(x["traitement"] in choix and len(x["mesure"]) >= 15 for x in r), any(int(x["criticite"]) >= 9 and x["traitement"] == "accepter" for x in r))
      PY
    expect:
      equals: "True False"
hints:
  - "R1 s'est produit cette nuit : d'après l'échelle, sa vraisemblance est de 4."
  - "Les traitements s'écrivent sans accent : reduire, transferer, eviter, accepter."
  - "Accepter demande aussi une justification dans la colonne mesure : pourquoi, et qui a décidé."
---

La directrice te demande : « Par quoi on commence ? » Voici cinq situations, telles que l'équipe les a décrites :

| Id | Situation |
|---|---|
| R1 | La nuit dernière, un inconnu a deviné le mot de passe du site et copié les dossiers de 1 200 patients |
| R2 | Les ordonnances sont sauvegardées sur le même serveur que les originaux ; un rançongiciel a touché une clinique voisine cette année |
| R3 | L'accueil reçoit chaque semaine des courriels frauduleux ; une fausse demande de virement a failli aboutir |
| R4 | Le serveur est dans une pièce fermée au deuxième étage ; une inondation du quartier a lieu environ tous les vingt ans |
| R5 | L'écran d'information de la salle d'attente, débranché du réseau, tombe parfois en panne |

**À toi** : évalue-les avec les échelles de la théorie, dans `risques/registre.csv`. La colonne `mesure` dit ce que tu proposes concrètement, ou pourquoi tu acceptes :

```text
id,vraisemblance,impact,criticite,traitement,mesure
R1,…
```

```bash
cd ~/cyber-akwaba && mkdir -p risques
nano risques/registre.csv
(head -n 1 risques/registre.csv; tail -n +2 risques/registre.csv | sort -t, -k4 -rn) | column -s, -t
```

Ta liste triée est ta réponse à la directrice. Plusieurs notations sont défendables pour R2, R3 et R4 : les vérifications contrôlent la cohérence, pas ton opinion. Demande-toi seulement si tu saurais **expliquer** chaque note.
