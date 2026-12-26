---
title: La qualité
points: 30
checks:
  - name: "site.yml applique le rôle durcissement, avec son tag"
    run: |-
      ansible-playbook site.yml --list-tags 2> /dev/null | grep "TASK TAGS" | grep -c "durcissement"
    expect:
      equals: "1"
  - name: "Relancé, le playbook ne change rien sur aucun des trois serveurs"
    run: |-
      ansible-playbook site.yml --check 2> /dev/null | grep -cE "^web[123] .*changed=0 .*failed=0"
    expect:
      equals: "3"
  - name: "Le projet passe ansible-lint sans aucune erreur"
    run: |-
      ansible-lint --offline -q > /dev/null 2>&1; echo "code=$?"
    expect:
      equals: "code=0"
hints:
  - "Un rôle de plus dans la liste roles: de site.yml, avec tags: durcissement, comme memo et nginx."
  - "Une tâche command sans changed_when casse l'idempotence et ansible-lint (chapitre 7)."
---

**Ce qui est attendu :**

- le rôle `durcissement` appliqué par `site.yml`, avec son **tag** ;
- un playbook **idempotent** : relancé, il ne change rien, sur les trois serveurs ;
- un projet qui passe **ansible-lint**.

✔️ **Projet terminé.** Un serveur neuf prêt en une commande, trois serveurs durcis par du code relu et validé : c'est la promesse de la gestion de configuration, tenue. Prochaine étape : le [cours Observabilité](/cours/observabilite).
