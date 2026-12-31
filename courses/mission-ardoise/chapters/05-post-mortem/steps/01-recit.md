---
title: Les faits
points: 50
checks:
  - name: "Les sections Résumé, Chronologie, Impact et Causes"
    run: |-
      grep -cE '^## (Résumé|Chronologie|Impact|Causes)$' livrables/post-mortem.md
    expect:
      equals: "4"
  - name: "Une chronologie d'au moins 6 événements horodatés, des sauvegardes à la reprise"
    run: |-
      sed -n '/^## Chronologie$/,/^## /p' livrables/post-mortem.md | grep -cE '^- .*[0-9]{1,2}[:h][0-9]{2}'
    expect:
      gt: 5
  - name: "L'impact chiffré : le RPO et le RTO réels"
    run: |-
      sed -n '/^## Impact$/,/^## /p' livrables/post-mortem.md | grep -ciE '(RPO|RTO).*[0-9]'
    expect:
      gt: 1
  - name: "Les causes vont au-delà de l'incendie : le dump tronqué et le WAL manquant"
    run: |-
      c=$(sed -n '/^## Causes$/,/^## /p' livrables/post-mortem.md); echo "$(grep -ciE 'tronqu|disque plein|no space' <<< "$c") $(grep -ciE 'WAL|segment|rclone' <<< "$c")"
    expect:
      matches: '^[1-9][0-9]* [1-9][0-9]*$'
hints:
  - "La chronologie se construit avec le journal de l'hébergeur et ta main courante : les sauvegardes, l'échec rclone, l'incendie, puis chaque étape de la reprise."
  - "L'incendie est le déclencheur. Les causes sont ce qui a transformé un incendie en perte de données."
---

Écris le début de `livrables/post-mortem.md` :

- `## Résumé` : en trois phrases, ce qui s'est passé, ce qui est perdu, où on en est ;
- `## Chronologie` : une ligne par événement, avec la date ou l'heure (UTC), depuis les sauvegardes de la veille jusqu'à la base vérifiée. Le journal de l'hébergeur et ta main courante te donnent tout ;
- `## Impact` : le **RPO** et le **RTO** réels, les écoles concernées, ce qu'elles doivent faire ;
- `## Causes` : ce qui a transformé un incendie en perte de données. Pour chaque cause, ce que le système permettait (et non qui s'est trompé).
