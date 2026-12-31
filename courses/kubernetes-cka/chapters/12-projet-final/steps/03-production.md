---
title: Tenir en production
points: 30
checks:
  - name: "Les mises à jour ne retirent aucun pod avant que son remplaçant soit prêt"
    run: |-
      kubectl -n projet get deployment memo -o jsonpath='{.spec.strategy.type} {.spec.strategy.rollingUpdate.maxUnavailable}'
    expect:
      equals: "RollingUpdate 0"
  - name: "Un PodDisruptionBudget garde au moins 2 pods pendant une maintenance"
    run: |-
      kubectl -n projet get pdb -o jsonpath='{range .items[*]}{.spec.minAvailable} {.status.expectedPods}{"\n"}{end}'
    expect:
      matches: "^2 [34]$"
  - name: "Un pod d'un autre namespace ne joint pas Mémo"
    run: |-
      kubectl -n default delete pod intrus-projet --ignore-not-found > /dev/null 2>&1; kubectl -n default run intrus-projet --restart=Never --image=busybox:1.37 -- sh -c 'wget -qO- -T 4 http://memo.projet.svc.cluster.local/sante > /dev/null 2>&1 && echo joignable || echo bloque' > /dev/null && kubectl -n default wait --for=jsonpath='{.status.phase}'=Succeeded pod/intrus-projet --timeout=3m > /dev/null 2>&1; kubectl -n default logs intrus-projet; kubectl -n default delete pod intrus-projet --wait=false > /dev/null 2>&1
    expect:
      equals: "bloque"
  - name: "La Gateway, elle, passe toujours"
    run: |-
      curl -s -H 'Host: projet.localhost' http://127.0.0.1:8088/sante
    expect:
      contains: '"statut": "ok"'
hints:
  - "maxUnavailable: 0 avec maxSurge: 1 : un pod en plus, puis un en moins."
  - "Le PodDisruptionBudget doit sélectionner les pods app: memo du namespace projet."
  - "La NetworkPolicy du chapitre 7 sert de modèle : n'autoriser que le namespace traefik."
---

**Ce qui est attendu :**

- une mise à jour qui ne fait jamais baisser le nombre de pods prêts (`RollingUpdate`, aucun pod indisponible) ;
- un PodDisruptionBudget qui garde **au moins 2** pods de Mémo disponibles : un `kubectl drain` attend alors qu'un pod soit recréé avant d'en évincer un autre ;
- une NetworkPolicy : seul le namespace `traefik` (la Gateway) peut joindre les pods de Mémo.

Pour le prouver à toi-même : `kubectl drain memo-worker2 --ignore-daemonsets --delete-emptydir-data`, observe `kubectl -n projet get pods -o wide -w` dans un autre terminal, puis `kubectl uncordon memo-worker2`.

`drain` refuse de vider un nœud qui porte un **pod sans contrôleur** (comme le pod `sonde` du chapitre 11, lancé avec `kubectl run`) : personne ne le recréerait ailleurs. Choisis l'autre nœud de travail, ou supprime ce pod de test.

⚠️ Après `uncordon`, les pods ne reviennent **pas** d'eux-mêmes sur le nœud : Kubernetes ne déplace jamais un pod qui tourne. Pour retrouver la répartition, recrée-les progressivement : `kubectl -n projet rollout restart deployment/memo` (sans coupure, grâce à ta stratégie de mise à jour).

✔️ **Projet terminé.** Tu as livré, seul, une application conforme aux règles d'une vraie plateforme : sécurité imposée, haute disponibilité, mises à jour sans coupure et réseau fermé. Quand tu as fini : `kind delete cluster --name memo`.
