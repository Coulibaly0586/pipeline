---
title: Écrire le cadrage
points: 60
checks:
  - name: "livrables/cadrage.md a ses cinq sections"
    run: |-
      grep -cE '^## (Problème|Données|Métrique|Coût des erreurs|Risques)$' livrables/cadrage.md
    expect:
      equals: "5"
  - name: "La section Données donne le nombre de transactions et le taux de fraude (environ 1,5 %)"
    run: |-
      s=$(sed -n '/^## Données$/,/^## /p' livrables/cadrage.md); echo "$(grep -cE '30[  ]?000' <<< "$s") $(grep -cE '1[,.]5 ?%|1[,.]48 ?%' <<< "$s")" | awk '{print ($1 > 0 && $2 > 0) ? "oui" : "non"}'
    expect:
      equals: "oui"
  - name: "La section Métrique retient la PR-AUC et le rappel, et dit pourquoi pas l'exactitude"
    run: |-
      s=$(sed -n '/^## Métrique$/,/^## /p' livrables/cadrage.md); echo "$(grep -ci 'pr-auc' <<< "$s") $(grep -ci 'rappel' <<< "$s") $(grep -ciE 'exactitude|accuracy' <<< "$s")" | awk '{print ($1 > 0 && $2 > 0 && $3 > 0) ? "oui" : "non"}'
    expect:
      equals: "oui"
  - name: "La section Coût des erreurs chiffre les deux erreurs (5 000 F CFA, le montant de la fraude) et le plafond de 5 %"
    run: |-
      s=$(sed -n '/^## Coût des erreurs$/,/^## /p' livrables/cadrage.md); echo "$(grep -cE '5[  ]?000' <<< "$s") $(grep -ci 'montant' <<< "$s") $(grep -cE '5 ?%' <<< "$s")" | awk '{print ($1 > 0 && $2 > 0 && $3 > 0) ? "oui" : "non"}'
    expect:
      equals: "oui"
  - name: "Au moins trois risques, dont celui des étiquettes qui arrivent en retard"
    run: |-
      s=$(sed -n '/^## Risques$/,/^## /p' livrables/cadrage.md); echo "$(grep -cE '^[-*] ' <<< "$s") $(grep -ciE 'retard|différ' <<< "$s")" | awk '{print ($1 > 2 && $2 > 0) ? "oui" : "non"}'
    expect:
      equals: "oui"
hints:
  - "Les titres de section doivent être exactement « ## Problème », « ## Données », « ## Métrique », « ## Coût des erreurs », « ## Risques »."
  - "Le taux de fraude de transactions.csv : environ 1,5 %. Écris-le avec son unité (« 1,5 % »)."
  - "Un risque se formule avec sa conséquence : « les fraudes ne sont connues qu'après la réclamation du client : on ne mesure la vraie performance qu'avec des jours de retard »."
---

Écris le cadrage dans `livrables/cadrage.md`. Une page, pas plus : c'est ce qu'Awa lira pour valider que tu as compris son besoin, et ce à quoi tu reviendras chaque fois qu'une décision sera difficile.

Cinq sections, dans cet ordre :

- `## Problème` : la décision que le modèle prend, à quel moment, et ce qui se passe aujourd'hui sans lui ;
- `## Données` : les fichiers, le nombre de transactions (« 30 000 »), le **taux de fraude** (avec son unité), les colonnes utiles, et ce qui n'y est pas (aucune donnée personnelle) ;
- `## Métrique` : comment tu compareras deux modèles (la **PR-AUC**), ce que tu suivras en production (le **rappel**), et pourquoi l'**exactitude** ne convient pas ici ;
- `## Coût des erreurs` : ce que coûte une fraude laissée passer, ce que coûte un client honnête bloqué (les chiffres sont dans la demande d'Awa), et la limite de l'équipe (5 % de transactions bloquées au plus) ;
- `## Risques` : une liste, chaque risque avec sa conséquence.

Puis commite-le. À partir de maintenant, chaque livrable va dans `livrables/`, et chaque étape se termine par un commit.

> Un bon cadrage n'a pas besoin d'être long : il doit être **chiffré**. « Les fraudes sont rares » ne sert à rien ; « 1,5 % des transactions, soit 443 fraudes sur 30 000 » dit immédiatement pourquoi l'exactitude est un piège et pourquoi la PR-AUC d'un modèle au hasard vaudra 0,015.
