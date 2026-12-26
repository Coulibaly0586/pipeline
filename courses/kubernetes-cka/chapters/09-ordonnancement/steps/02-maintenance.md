---
title: Mettre un nœud en maintenance
points: 40
checks:
  - name: "rapports/maintenance.txt garde la trace du drain"
    run: |-
      grep -c "drained" rapports/maintenance.txt
    expect:
      gt: 0
  - name: "Le nœud memo-worker2 accepte de nouveau des pods"
    run: |-
      kubectl get node memo-worker2 -o jsonpath='{.spec.unschedulable}{"|"}'
    expect:
      equals: "|"
  - name: "Tout est revenu : rapide (2 pods) et Mémo (1 pod)"
    run: |-
      echo "$(kubectl -n planif get deployment rapide -o jsonpath='{.status.readyReplicas}') $(kubectl -n memo get deployment memo -o jsonpath='{.status.availableReplicas}')"
    expect:
      equals: "2 1"
hints:
  - "drain refuse les pods sans contrôleur (un pod lancé à la main) : supprime-les d'abord."
  - "Après uncordon, les pods Pending sont placés en quelques secondes."
---

Avant toute maintenance, regarde ce qui tourne sur le nœud :

```bash
kubectl get pods -A -o wide --field-selector spec.nodeName=memo-worker2
```

Vide-le, en gardant la trace :

```bash
kubectl drain memo-worker2 --ignore-daemonsets --delete-emptydir-data --timeout=3m | tee rapports/maintenance.txt
kubectl get nodes                                # memo-worker2 : SchedulingDisabled
kubectl -n planif get pods -o wide               # rapide : Pending, aucun autre nœud n'a disque=ssd
kubectl -n memo get pods -o wide                 # si Mémo était sur memo-worker2 : Pending (volume local)
```

Les pods de `rapide` attendent : leur `nodeSelector` ne laisse aucun autre choix. Si Mémo était sur ce nœud, il attend aussi : son volume est sur le disque de memo-worker2. La maintenance est finie :

```bash
kubectl uncordon memo-worker2
kubectl -n planif rollout status deployment/rapide
kubectl -n memo rollout status deployment/memo
```
