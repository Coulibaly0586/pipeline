---
title: Les leçons et les actions
points: 50
checks:
  - name: "Les sections « Ce qui a bien marché » et « Actions »"
    run: |-
      grep -cE '^## (Ce qui a bien marché|Actions)$' livrables/post-mortem.md
    expect:
      equals: "2"
  - name: "Au moins 3 actions, chacune avec un porteur et une échéance"
    run: |-
      sed -n '/^## Actions$/,/^## /p' livrables/post-mortem.md | grep -cE '^- .+\(porteur : [^,)]+, échéance : [^)]+\)$'
    expect:
      gt: 2
  - name: "Sans reproche : aucune recherche de coupable"
    run: |-
      grep -ciE 'faute|coupable|incompéten|négligen|aurai(t|ent) dû' livrables/post-mortem.md
    expect:
      equals: "0"
hints:
  - "Une action se vérifie : « ajouter le garde-fou au compose.yaml » plutôt que « faire plus attention »."
  - "Format attendu : - Ajouter un test de déploiement (porteur : Inès, échéance : 15 janvier)"
  - "« L'équipe aurait dû… » est un reproche : décris plutôt ce que le système permettait."
---

Termine le post-mortem :

- `## Ce qui a bien marché` : ce qu'on garde (l'alerte métier a sonné avant la plupart des clients ; les notes ont été mises à l'abri avant le retour arrière…) ;
- `## Actions` : au moins trois actions **concrètes**, chacune sous la forme :

  ```text
  - Ce qu'on fait (porteur : qui, échéance : quand)
  ```

Relis-le en te mettant à la place de l'équipe de développement : te sentirais-tu accusé ? Si oui, réécris la phrase en décrivant **le système**, pas les personnes.

✔️ **Fin de l'astreinte.** Une fois les cinq jalons validés, la mission s'ajoute à ton profil.
