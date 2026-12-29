---
title: Le README d'exploitation
points: 50
checks:
  - name: "livrables/README-exploitation.md a ses cinq sections"
    run: |-
      grep -cE '^## (Architecture|Déployer une nouvelle version|Revenir en arrière|Les données|En cas de panne)$' livrables/README-exploitation.md
    expect:
      equals: "5"
  - name: "Il explique le retour arrière par Git (git revert), et nomme Argo CD"
    run: |-
      f=livrables/README-exploitation.md; echo "$(grep -c 'git revert' $f) $(grep -ci 'argo cd' $f)" | awk '{print ($1 > 0 && $2 > 0) ? "oui" : "non"}'
    expect:
      equals: "oui"
  - name: "Il dit où sont les données, et comment les sauvegarder"
    run: |-
      sed -n '/^## Les données$/,/^## /p' livrables/README-exploitation.md | grep -cE '/app/data|kubectl cp|sauvegard'
    expect:
      gt: 1
  - name: "Il contient des commandes à copier (au moins trois blocs de code)"
    run: |-
      echo $(( $(grep -c '^```' livrables/README-exploitation.md) / 2 ))
    expect:
      gt: 2
hints:
  - "Écris-le pour quelqu'un qui n'a pas suivi la mission : nomme le dépôt, le namespace, l'Application."
  - "Teste chaque commande que tu écris : un README faux est pire qu'aucun README."
---

Écris `livrables/README-exploitation.md` pour l'équipe, avec ces sections, dans cet ordre (la théorie) :

- `## Architecture`
- `## Déployer une nouvelle version`
- `## Revenir en arrière`
- `## Les données`
- `## En cas de panne`

Des commandes à copier dans des blocs de code, et des phrases courtes. Relis-le en te demandant : « si je reçois l'alerte à 3 h du matin sans avoir jamais vu Mémo, est-ce que je m'en sors ? »
