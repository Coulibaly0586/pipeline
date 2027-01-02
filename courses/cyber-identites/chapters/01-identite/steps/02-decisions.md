---
title: Décider, et repérer l'incident
points: 35
checks:
  - name: "revue/decisions.csv donne la bonne décision pour chaque compte signalé"
    run: |-
      python3 - <<'PY'
      import csv
      bon = {"accueil": "remplacer", "adjoua": "desactiver", "stagiaire2025": "desactiver", "svc-ancien-labo": "desactiver",
             "serge": "retirer-role", "nadege": "retirer-role", "yves": "verifier"}
      r = {x["compte"]: x["decision"] for x in csv.DictReader(open("revue/decisions.csv", encoding="utf-8"))}
      print("juste" if r == bon else "à revoir : " + ", ".join(sorted(k for k in bon.keys() | r.keys() if r.get(k) != bon.get(k))))
      PY
    expect:
      equals: "juste"
  - name: "revue/incident.txt nomme le compte utilisé après le départ de son titulaire"
    run: |-
      printf %s "$(head -n 1 revue/incident.txt | tr -d '\r ')" | sha256sum | cut -c1-16
    expect:
      equals: "75db856841064c79"
hints:
  - "remplacer : ce compte sert tous les jours à plusieurs personnes, le couper d'un coup bloquerait l'accueil."
  - "yves est présent dans le personnel : congé, mission, ou droit inutile ? On pose la question avant de couper."
  - "Incident : compare date_depart (personnel.csv) et derniere_connexion (comptes.csv)."
---

Une liste d'anomalies ne corrige rien. Chacune demande une **décision**, prise avec le responsable du service : c'est lui qui sait, pas l'informatique.

| Décision | Quand |
|---|---|
| `desactiver` | personne de légitime ne s'en sert |
| `retirer-role` | la personne est là, mais un de ses droits est de trop |
| `remplacer` | un compte partagé, à remplacer par des comptes nominatifs |
| `verifier` | la situation peut être normale : demander d'abord |

**À toi** :

1. `revue/decisions.csv`, avec l'en-tête `compte,decision` et une ligne par compte signalé (sept comptes) ;
2. `revue/incident.txt` : sur la première ligne, le nom du compte qui a servi **après** le départ de son titulaire.

Ce compte-là n'est pas une simple négligence. Quelqu'un s'en est servi : on **garde les journaux**, on désactive, et on enquête (cours **Fondamentaux de la cybersécurité**).
