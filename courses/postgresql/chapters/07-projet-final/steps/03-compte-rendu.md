---
title: Le compte rendu de migration
points: 20
checks:
  - name: "livrables/migration.md a ses sections"
    run: |-
      grep -cE '^## (Ce qui a été fait|Les vérifications|Le retour arrière)$' livrables/migration.md
    expect:
      equals: "3"
  - name: "Les versions annoncées sont les vraies"
    run: |-
      grep -cE '^Version avant : 17$|^Version après : 18$' livrables/migration.md
    expect:
      equals: "2"
  - name: "Le nombre de notes annoncé est celui de db18"
    run: |-
      annonce=$(grep -oE '^Notes migrées : [0-9]+' livrables/migration.md | grep -oE '[0-9]+$'); reel=$(docker compose exec -T db18 psql -U admin -d memo -tAc "SELECT count(*) FROM notes WHERE texte <> 'écrite en 18'"); [ -n "$annonce" ] && [ "$annonce" = "$reel" ] && echo juste || echo "annoncé ${annonce:-rien}, réel $reel"
    expect:
      equals: "juste"
hints:
  - "Les lignes de chiffres s'écrivent exactement : « Version avant : 17 », « Version après : 18 », « Notes migrées : N »."
  - "Notes migrées : le nombre de notes de db18, sans celles écrites pendant tes vérifications (« écrite en 18 »)."
---

Écris `livrables/migration.md`, pour l'équipe :

- `## Ce qui a été fait` : les étapes, dans l'ordre ;
- `## Les vérifications` : ce que tu as contrôlé, avec ces lignes, exactement sous cette forme :

  ```text
  Version avant : 17
  Version après : 18
  Notes migrées : 201234
  ```

- `## Le retour arrière` : comment revenir sur PostgreSQL 17 si un problème apparaît demain (l'instance 17 et son volume sont toujours là).

✔️ **Fin du cours.** Une fois les sept chapitres validés, le certificat « PostgreSQL pour le DevOps » s'ajoute à ton profil.
