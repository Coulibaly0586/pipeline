---
title: Ton plan
points: 50
checks:
  - name: "metiers/mon-plan.md a ses quatre parties"
    run: |-
      grep -cE "^## (Le métier que je vise|Ce que je sais déjà|Ce que j'apprends ensuite|Ma preuve)$" metiers/mon-plan.md
    expect:
      equals: "4"
  - name: "Chaque partie est remplie (au moins 15 mots)"
    run: |-
      python3 - <<'PY'
      import re
      parties = re.split(r"^## .*$", open("metiers/mon-plan.md", encoding="utf-8").read(), flags=re.M)[1:]
      print(len(parties) >= 4 and all(len(p.split()) >= 15 for p in parties))
      PY
    expect:
      equals: "True"
  - name: "La prochaine étape a une date"
    run: |-
      grep -cE '20[0-9]{2}-[0-9]{2}-[0-9]{2}' metiers/mon-plan.md
    expect:
      gt: 0
hints:
  - "Les titres doivent être exacts, avec ## et une espace devant."
  - "Une date au format 2027-03-31."
---

« Tout savoir en cybersécurité » n'est pas un plan : personne n'y arrive. Choisir une direction, si. Elle pourra changer.

**À toi** : écris `metiers/mon-plan.md`, pour toi, en quatre parties :

- `## Le métier que je vise` : lequel, et pourquoi lui plutôt qu'un autre. Trois offres d'emploi lues aident beaucoup ;
- `## Ce que je sais déjà` : sois précis. « Je sais lire un journal web et trouver une force brute » vaut mieux que « bases en sécurité » ;
- `## Ce que j'apprends ensuite` : deux ou trois choses, avec une **date** (`AAAA-MM-JJ`) pour la première ;
- `## Ma preuve` : ce que tu pourras montrer. Par exemple le rapport du projet final de ce cours.

| Si tu aimes… | Regarde vers | Cours de la plateforme |
|---|---|---|
| enquêter, recouper, rester calme | SOC, réponse à incident | Linux, Réseau, Observabilité |
| chercher la faille, comprendre les détails | test d'intrusion | Linux, Réseau, Python, Docker |
| construire et automatiser | DevSecOps, ingénierie | DevSecOps, Vault, Sécurité de Kubernetes |
| organiser, écrire, convaincre | gouvernance | ce cours, puis les normes et le droit |
