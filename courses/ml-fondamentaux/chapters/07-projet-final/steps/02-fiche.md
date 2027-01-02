---
title: La fiche du modèle
points: 40
checks:
  - name: "FICHE_MODELE.md a ses six sections : usage, données, performance, seuil, équité, limites"
    run: |-
      for s in usage donn perform seuil quit limite; do grep -iE '^#+ ' FICHE_MODELE.md | grep -ci "$s" > /dev/null && echo "$s"; done | wc -l | tr -d ' '
    expect:
      equals: "6"
  - name: "La fiche donne l'AUC mesurée, et le ratio des taux d'accord"
    run: |-
      grep -cE '0[.,]8[0-9]' FICHE_MODELE.md > /dev/null && grep -cE '0[.,]99|98[.,]9 ?%' FICHE_MODELE.md > /dev/null && echo chiffrée
    expect:
      equals: "chiffrée"
  - name: "La fiche dit quelles variables sont écartées, et pourquoi"
    run: |-
      grep -c 'relance_envoyee' FICHE_MODELE.md > /dev/null && grep -ci 'sexe' FICHE_MODELE.md > /dev/null && echo expliquée
    expect:
      equals: "expliquée"
hints:
  - "Les sections se repèrent à leur titre : « ## Usage », « ## Données »… (le mot peut faire partie d'un titre plus long)."
  - "Le ratio de resultats.json est 0,989 : écris-le arrondi, 0,99."
---

Écris `FICHE_MODELE.md` pour la direction de Kori. Pas de jargon sans explication : « une AUC de 0,81 » ne dit rien à un directeur ; « classe correctement un prêt en défaut avant un prêt remboursé 8 fois sur 10 » lui parle.

Prends tes chiffres dans `resultats.json`, et reprends ce que tu as appris en route :

- ce qui a été nettoyé (doublons, revenu impossible), et pourquoi `relance_envoyee` et `sexe` ne sont pas des entrées ;
- le coût des erreurs au seuil retenu, face au seuil de 0,5 ;
- l'équité par sexe **et** par secteur (chapitre 6) ;
- les limites : un an de données, une seule agence, des coûts estimés, le secteur lié au sexe…

Une bonne fiche de modèle dit aussi ce qui **n'a pas** été vérifié.
