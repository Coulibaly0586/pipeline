---
title: Le compte rendu pour Awa
points: 50
checks:
  - name: "livrables/compte-rendu.md a ses quatre sections"
    run: |-
      grep -cE '^## (Ce qui est en place|La campagne|Les chiffres|La suite)$' livrables/compte-rendu.md
    expect:
      equals: "4"
  - name: "La campagne est racontée avec les deux rappels, avant et après le réentraînement"
    run: |-
      sed -n '/^## La campagne$/,/^## /p' livrables/compte-rendu.md | grep -oE '0[,.][0-9]{2}|[0-9]{1,2} ?%' | sort -u | wc -l
    expect:
      gt: 1
  - name: "Les chiffres sont en F CFA : ce que la fraude a coûté, ce que le modèle a évité"
    run: |-
      sed -n '/^## Les chiffres$/,/^## /p' livrables/compte-rendu.md | grep -ciE 'F ?CFA'
    expect:
      gt: 0
  - name: "La suite propose au moins deux actions"
    run: |-
      sed -n '/^## La suite$/,/^## /p' livrables/compte-rendu.md | grep -cE '^[-*] '
    expect:
      gt: 1
  - name: "Tous les livrables sont commités, et le dépôt est propre"
    run: |-
      echo "$(git ls-files livrables | grep -cE '(cadrage|RUNBOOK|FICHE_MODELE|compte-rendu)\.md$') $(git status --porcelain -- livrables decision.yaml entrainement api tests | wc -l)"
    expect:
      equals: "4 0"
hints:
  - "Les titres exacts : « ## Ce qui est en place », « ## La campagne », « ## Les chiffres », « ## La suite »."
  - "Les deux rappels viennent de performance_reelle.py sur issues_lot_campagne.csv, avec --version de l'ancien puis du nouveau champion."
  - "« 4 1 » ou plus : il reste des fichiers modifiés ou non suivis ; git status les montre."
---

Écris `livrables/compte-rendu.md`, pour Awa. Une page, des phrases courtes, des chiffres :

- `## Ce qui est en place` : ce que fait le service, comment un modèle arrive en production (les tests, la barrière), comment on le surveille ;
- `## La campagne` : ce qui s'est passé, le rappel **avant** et **après** le réentraînement, sur le même lot ;
- `## Les chiffres` : en F CFA, ce que les fraudes manquées ont coûté avec l'ancien modèle, et avec le nouveau, sur la campagne ; le taux de blocage, et ce qu'il représente pour le service client ;
- `## La suite` : tes recommandations, en liste (ce que le modèle ne fera pas seul, ce qu'il faudrait automatiser ensuite, à quel rythme réentraîner).

Puis le dernier commit : tous les livrables, et un dépôt propre (`git status` ne montre plus rien à commiter dans ton code et tes livrables).

> Dis aussi ce qui ne marche pas encore. Un compte rendu qui n'annonce que des succès inspire moins confiance qu'un compte rendu qui dit « le modèle arrête maintenant 55 % des fraudes de la campagne ; pour le reste, je recommande une confirmation par SMS ».
