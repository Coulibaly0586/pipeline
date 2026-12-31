---
title: Prévenir les écoles
points: 50
checks:
  - name: "Le message donne le début de la période perdue (la dernière note récupérée)"
    run: |-
      grep -cE '(0?9[:h ]+58|10[:h ]+0?0)' livrables/message-ecoles.md
    expect:
      gt: 0
  - name: "… et sa fin (la dernière écriture, ou l'incendie)"
    run: |-
      grep -cE '14[:h ]+(28|29|3[0-7])' livrables/message-ecoles.md
    expect:
      gt: 0
  - name: "Il dit ce qu'il faut faire : ressaisir"
    run: |-
      grep -ciE 'ressaisi|saisir à nouveau|saisir de nouveau|re-saisi' livrables/message-ecoles.md
    expect:
      gt: 0
  - name: "Sans jargon technique"
    run: |-
      grep -ciE 'WAL|segment|pg_|postgres|RPO|restore|recovery|dump' livrables/message-ecoles.md
    expect:
      equals: "0"
hints:
  - "Les heures du journal sont en UTC : précise le fuseau dans le message (« heure de Paris », par exemple, une heure de plus en hiver)."
  - "Les écoles ne savent pas ce qu'est un WAL, et n'ont pas besoin de le savoir : ce qui compte, c'est quelles notes ressaisir."
---

Karim enverra le message aux trois établissements. Écris-le dans `livrables/message-ecoles.md` :

- ce qui s'est passé, en une phrase ;
- **ce qui est perdu** : la période exacte, avec le jour, les heures, et le fuseau ;
- **ce qu'ils doivent faire** : ressaisir les notes de cette période ;
- ce qui est intact ;
- à qui répondre en cas de question.

Relis-le en te mettant à la place d'une enseignante qui ne connaît rien aux bases de données.

> Les heures des journaux sont en UTC. Si tu les convertis (heure de Paris en hiver : UTC + 1), garde aussi l'heure UTC entre parenthèses : c'est ce qui sera vérifié.
