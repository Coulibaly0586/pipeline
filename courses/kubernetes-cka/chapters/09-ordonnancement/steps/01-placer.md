---
title: Placer les pods sur les bons nœuds
points: 40
checks:
  - name: "memo-worker2 porte le label disque=ssd"
    run: |-
      kubectl get node memo-worker2 -o jsonpath='{.metadata.labels.disque}'
    expect:
      equals: "ssd"
  - name: "Les 2 pods de rapide tournent sur memo-worker2, et seulement là"
    run: |-
      echo "$(kubectl -n planif get deployment rapide -o jsonpath='{.status.readyReplicas}') $(kubectl -n planif get pods -l app=rapide -o jsonpath='{range .items[*]}{.spec.nodeName}{"\n"}{end}' | sort -u | paste -sd,)"
    expect:
      equals: "2 memo-worker2"
  - name: "Le pod agent tolère le taint du plan de contrôle et y tourne"
    run: |-
      echo "$(kubectl -n planif get deployment agent -o jsonpath='{.status.readyReplicas}') $(kubectl -n planif get pods -l app=agent -o jsonpath='{.items[0].spec.nodeName}')"
    expect:
      equals: "1 memo-control-plane"
hints:
  - "kubectl describe node memo-control-plane | grep Taints montre le taint à tolérer."
  - "Un pod en Pending : kubectl describe pod donne la raison du scheduler (node(s) didn't match…, untolerated taint…)."
---

Un namespace d'essai, et un label sur un nœud de travail :

```bash
cd ~/memo-k8s
kubectl create namespace planif
kubectl label node memo-worker2 disque=ssd
kubectl get nodes -L disque
kubectl describe node memo-control-plane | grep Taints
```

`manifests/planif.yaml` : `rapide` ne va que sur un nœud `disque=ssd` ; `agent` va sur le plan de contrôle, dont il tolère le taint.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: rapide
  namespace: planif
spec:
  replicas: 2
  selector:
    matchLabels:
      app: rapide
  template:
    metadata:
      labels:
        app: rapide
    spec:
      nodeSelector:
        disque: ssd
      containers:
        - name: memo
          image: memo:1.1.0
          resources:
            requests:
              cpu: 20m
              memory: 32Mi
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: agent
  namespace: planif
spec:
  replicas: 1
  selector:
    matchLabels:
      app: agent
  template:
    metadata:
      labels:
        app: agent
    spec:
      nodeSelector:
        node-role.kubernetes.io/control-plane: ""
      tolerations:
        - key: node-role.kubernetes.io/control-plane
          operator: Exists
          effect: NoSchedule
      containers:
        - name: memo
          image: memo:1.1.0
          resources:
            requests:
              cpu: 20m
              memory: 32Mi
```

```bash
kubectl apply -f manifests/planif.yaml
kubectl -n planif rollout status deployment/rapide
kubectl -n planif rollout status deployment/agent
kubectl -n planif get pods -o wide        # colonne NODE
```

Essaie de retirer la toleration d'`agent` (puis remets-la) : son pod reste en `Pending`, et `kubectl describe pod` cite le taint non toléré.
