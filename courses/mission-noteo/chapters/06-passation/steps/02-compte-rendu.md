---
title: Le compte rendu pour Camille
points: 50
checks:
  - name: "livrables/compte-rendu.md a ses trois sections"
    run: |-
      grep -cE '^## (Ce qui a été fait|Les chiffres|Les risques et la suite)$' livrables/compte-rendu.md
    expect:
      equals: "3"
  - name: "Le nombre de notes migrées annoncé est celui du cluster"
    run: |-
      annonce=$(grep -oE '^Notes migrées : [0-9]+' livrables/compte-rendu.md | grep -oE '[0-9]+$'); reel=$(curl -s http://127.0.0.1:8095/notes | python3 -c "import json, sys; print(len(json.load(sys.stdin)))"); [ -n "$annonce" ] && [ "$annonce" = "$reel" ] && echo "juste" || echo "annoncé ${annonce:-rien}, réel $reel"
    expect:
      equals: "juste"
  - name: "Les erreurs pendant la mise à jour annoncées sont celles de la mesure"
    run: |-
      annonce=$(grep -oE '^Erreurs pendant la mise à jour : [0-9]+' livrables/compte-rendu.md | grep -oE '[0-9]+$'); reel=$(grep -cv '^200$' livrables/mesure-mise-a-jour.txt); [ -n "$annonce" ] && [ "$annonce" = "$reel" ] && echo "juste" || echo "annoncé ${annonce:-rien}, mesuré $reel"
    expect:
      equals: "juste"
  - name: "Il nomme au moins deux risques ou suites à donner"
    run: |-
      sed -n '/^## Les risques et la suite$/,/^## /p' livrables/compte-rendu.md | grep -cE '^[-*] '
    expect:
      gt: 1
hints:
  - "Les deux lignes de chiffres s'écrivent exactement ainsi : « Notes migrées : 6 » et « Erreurs pendant la mise à jour : 0 »."
  - "Un risque qui reste, par exemple : les notes ne sont sauvegardées nulle part ailleurs que sur le volume du nœud."
---

Écris le compte rendu pour Camille, `livrables/compte-rendu.md` : court, factuel, chiffré.

- `## Ce qui a été fait` : ce qui est livré, en quelques puces ;
- `## Les chiffres` : avec, exactement sous cette forme (les vérifications les confrontent à la réalité) :

  ```text
  Notes migrées : 6
  Erreurs pendant la mise à jour : 0
  ```

- `## Les risques et la suite` : ce qui reste fragile, et ce que tu proposes.

Les chiffres doivent être **les tiens** : ceux du cluster et de ta mesure, pas ceux de l'exemple.

✔️ **Fin de la mission.** Une fois les six jalons validés, le badge de la mission s'ajoute à ton profil.
