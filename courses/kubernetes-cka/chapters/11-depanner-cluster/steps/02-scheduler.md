---
title: Le scheduler ne démarre plus
points: 40
checks:
  - name: "rapports/plan-de-controle.txt montre le scheduler en échec"
    run: |-
      grep -cE "kube-scheduler-memo-control-plane .*(Error|CrashLoopBackOff|RunContainerError|StartError|CreateContainerError)" rapports/plan-de-controle.txt
    expect:
      gt: 0
  - name: "Le scheduler tourne de nouveau, avec la bonne commande"
    run: |-
      kubectl -n kube-system get pod kube-scheduler-memo-control-plane -o jsonpath='{.spec.containers[0].command[0]} {.status.phase}'
    expect:
      equals: "kube-scheduler Running"
  - name: "Le pod sonde, resté Pending pendant la panne, a été placé"
    run: |-
      kubectl -n planif get pod sonde -o jsonpath='{.status.phase}'
    expect:
      equals: "Running"
hints:
  - "Le manifeste du scheduler : /etc/kubernetes/manifests/kube-scheduler.yaml, sur memo-control-plane."
  - "Après correction du fichier, le kubelet recrée le pod en quelques secondes."
---

Un collègue a « juste modifié une ligne » dans le manifeste du scheduler. Reproduis son erreur :

```bash
cd ~/memo-k8s
docker exec memo-control-plane sed -i 's#^    - kube-scheduler$#    - kube-schedulerr#' /etc/kubernetes/manifests/kube-scheduler.yaml
kubectl -n planif run sonde --image=memo:1.1.0
kubectl -n planif get pod sonde                    # Pending… pour toujours
kubectl -n planif describe pod sonde | tail -3     # Events: <none> : personne n'a essayé de le placer
```

Aucun événement : le scheduler est absent. Regarde le plan de contrôle, en gardant la trace (attends que le pod du scheduler soit en erreur) :

```bash
kubectl -n kube-system get pods -l tier=control-plane
kubectl -n kube-system get pods -l component=kube-scheduler | tee rapports/plan-de-controle.txt
kubectl -n kube-system describe pod kube-scheduler-memo-control-plane | grep -iE "message|reason" | head
docker exec memo-control-plane grep -A3 "command:" /etc/kubernetes/manifests/kube-scheduler.yaml
```

`executable file not found` : la commande est `kube-schedulerr`. Corrige le manifeste, le kubelet fait le reste :

```bash
docker exec memo-control-plane sed -i 's#^    - kube-schedulerr$#    - kube-scheduler#' /etc/kubernetes/manifests/kube-scheduler.yaml
kubectl -n kube-system wait --for=condition=Ready pod -l component=kube-scheduler --timeout=3m
kubectl -n planif wait --for=condition=Ready pod/sonde --timeout=2m
```

✔️ **Fin du cours Kubernetes.** Mémo tourne sur un cluster à trois nœuds : déployé avec sondes et limites, publié par la Gateway API, configuré, persistant, mis à jour, isolé par RBAC et NetworkPolicy. Et tu sais aussi tenir le cluster : placer les pods, entretenir un nœud, sauvegarder et restaurer etcd, réparer un nœud ou le plan de contrôle. Suite logique : le cours **Sécurité de Kubernetes**. Quand tu as fini : `kind delete cluster --name memo`.
