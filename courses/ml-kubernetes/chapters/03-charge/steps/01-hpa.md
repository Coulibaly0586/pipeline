---
title: Mesurer, puis mettre à l'échelle
points: 40
checks:
  - name: "metrics-server donne la consommation des pods de l'API"
    run: |-
      kubectl --context kind-kori -n kori top pods -l app=kori-api --no-headers 2> /dev/null | grep -cE "[0-9]+m +[0-9]+Mi"
    expect:
      gt: 1
  - name: "Le HPA kori-api vise 70 % de CPU, avec au moins 2 pods et au plus 5 ou 6"
    run: |-
      kubectl --context kind-kori -n kori get hpa kori-api -o jsonpath='{.spec.metrics[0].resource.target.averageUtilization} {.spec.minReplicas} {.spec.maxReplicas}'
    expect:
      matches: "^70 [2-4] [56]$"
  - name: "Il lit bien la mesure (et n'affiche pas <unknown>)"
    run: |-
      kubectl --context kind-kori -n kori get hpa kori-api -o jsonpath='{.status.conditions[?(@.type=="ScalingActive")].status}'
    expect:
      equals: "True"
  - name: "k8s/api.yaml ne fixe plus le nombre de pods : c'est le HPA qui décide"
    run: |-
      grep -cE '^  replicas:' k8s/api.yaml
    expect:
      equals: "0"
hints:
  - "« Metrics API not available » : attends une minute après l'installation, puis regarde kubectl -n kube-system logs deployment/metrics-server."
  - "« x509: cannot validate certificate » dans ses journaux : il manque --kubelet-insecure-tls, nécessaire sur kind seulement."
  - "cpu: <unknown>/70% : les pods n'ont pas de requests.cpu, ou la première mesure n'est pas encore arrivée."
---

Installe metrics-server. L'option `--kubelet-insecure-tls` est propre à kind, dont les nœuds ont des certificats non signés : **jamais en production**.

```bash
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/download/v0.9.2/components.yaml
kubectl -n kube-system patch deployment metrics-server --type=json \
  -p '[{"op": "add", "path": "/spec/template/spec/containers/0/args/-", "value": "--kubelet-insecure-tls"}]'
kubectl -n kube-system rollout status deployment/metrics-server --timeout=3m
```

`k8s/hpa.yaml` :

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata: { name: kori-api, namespace: kori }
spec:
  scaleTargetRef: { apiVersion: apps/v1, kind: Deployment, name: kori-api }
  minReplicas: 2
  maxReplicas: 5
  metrics:
    - type: Resource
      resource: { name: cpu, target: { type: Utilization, averageUtilization: 70 } }
  behavior:
    scaleDown: { stabilizationWindowSeconds: 60 }
```

Avant de l'appliquer, retire `replicas: 2` de `k8s/api.yaml`. Sinon, chaque `kubectl apply` ramènerait l'API à 2 pods, en pleine charge :

```bash
cd ~/kori-k8s
sed -i '/^  replicas: 2$/d' k8s/api.yaml
kubectl apply -f k8s/hpa.yaml -f k8s/api.yaml
kubectl -n kori get hpa
kubectl -n kori top pods
```

> Un piège réel : au moment où le champ `replicas` disparaît, Kubernetes le remet à sa valeur par défaut, **1**, et le HPA remonte à 2 quelques secondes plus tard. Sans gravité ici ; sur une production à 20 pods, on retire d'abord le champ de la dernière configuration appliquée (`kubectl apply edit-last-applied`).
