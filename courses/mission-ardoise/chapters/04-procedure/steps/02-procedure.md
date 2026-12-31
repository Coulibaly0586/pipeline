---
title: La procédure
points: 40
checks:
  - name: "Les sections Prérequis, Restaurer, Vérifier et Durées"
    run: |-
      grep -cE '^## (Prérequis|Restaurer|Vérifier|Durées)$' livrables/procedure.md
    expect:
      equals: "4"
  - name: "Elle s'appuie sur restaurer.sh, et donne la bonne version de PostgreSQL"
    run: |-
      echo "$(grep -c 'restaurer.sh' livrables/procedure.md) $(grep -ciE 'postgre(sql|s)?[ :-]*17' livrables/procedure.md)"
    expect:
      matches: '^[1-9][0-9]* [1-9][0-9]*$'
  - name: "Les durées : le RTO technique mesuré, et le RTO réel de l'incident"
    run: |-
      sed -n '/^## Durées$/,/^## /p' livrables/procedure.md | grep -ciE 'RTO.*[0-9]+ ?(s|min|h|secondes?|minutes?|heures?)'
    expect:
      gt: 1
hints:
  - "Le RTO technique est dans livrables/essai.log ; le RTO réel va de l'incendie (journal de l'hébergeur) à la base vérifiée (main courante)."
  - "Écris pour un collègue qui ne connaît pas Ardoise : où est le bucket, qui a les accès, quelle machine utiliser."
---

Le script ne suffit pas : écris `livrables/procedure.md`, la page qu'un collègue suivra la prochaine fois, sans toi :

- `## Prérequis` : une machine avec Docker, le bucket et ses accès, la version de PostgreSQL (et pourquoi celle-là) ;
- `## Restaurer` : les commandes, dans l'ordre, avec `restaurer.sh` ;
- `## Vérifier` : ce qu'on contrôle avant de rouvrir (sortie de récupération, volumes de données, donnée la plus récente, connexion de l'application, mot de passe applicatif changé) ;
- `## Durées` : le **RTO technique** mesuré (`livrables/essai.log`) et le **RTO réel** de l'incident (de l'incendie à la base vérifiée, d'après ta main courante), sur deux lignes qui commencent par « RTO ».

Ajoute, si tu veux, une section sur ce qu'il faut faire si le script échoue (le dump de l'avant-veille reste un plan de secours).
