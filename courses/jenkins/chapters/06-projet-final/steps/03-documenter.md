---
title: La procédure de reconstruction
points: 20
checks:
  - name: "RECONSTRUIRE.md donne les commandes de la reconstruction"
    run: |-
      echo "$(grep -c 'docker volume rm' RECONSTRUIRE.md) $(grep -c 'docker compose up' RECONSTRUIRE.md)"
    expect:
      matches: '^[1-9][0-9]* [1-9][0-9]*$'
  - name: "Il dit quels secrets il faut, et où (.env)"
    run: |-
      grep -oE 'JENKINS_ADMIN_PASSWORD|MEMO_JETON|AGENT_PUBKEY' RECONSTRUIRE.md | sort -u | wc -l | tr -d ' '
    expect:
      equals: "3"
  - name: "Il dit ce qui ne revient pas (l'historique des builds)"
    run: |-
      grep -ciE 'historique' RECONSTRUIRE.md
    expect:
      gt: 0
hints:
  - "Écris-le pour quelqu'un qui ne connaît pas Jenkins : chaque commande, dans l'ordre, et comment vérifier que c'est revenu."
---

Écris `~/memo-jenkins/RECONSTRUIRE.md`, la procédure de l'équipe :

- les secrets nécessaires (`JENKINS_ADMIN_PASSWORD`, `MEMO_JETON`, `AGENT_PUBKEY` et la clé `agent_key`), et où les mettre ;
- les commandes de la reconstruction, dans l'ordre ;
- comment vérifier que tout est revenu ;
- ce qui ne revient **pas** (l'historique des builds), et pourquoi ce n'est pas grave.

✔️ **Fin du cours.** Une fois les six chapitres validés, le certificat « Jenkins - l'intégration continue en entreprise » s'ajoute à ton profil.
