---
title: Écrire le Deployment de Mémo
points: 55
checks:
  - name: "Deux réplicas disponibles"
    run: |-
      kubectl -n memo get deployment memo -o jsonpath='{.status.availableReplicas}'
    expect:
      equals: "2"
  - name: "Les sondes readiness et liveness interrogent /sante"
    run: |-
      kubectl -n memo get deployment memo -o jsonpath='{.spec.template.spec.containers[0].readinessProbe.httpGet.path} {.spec.template.spec.containers[0].livenessProbe.httpGet.path}'
    expect:
      equals: "/sante /sante"
  - name: "Le conteneur ne tourne pas en root et a des limites de ressources"
    run: |-
      kubectl -n memo get deployment memo -o jsonpath='{.spec.template.spec.securityContext.runAsNonRoot} {.spec.template.spec.containers[0].resources.limits.memory}'
    expect:
      equals: "true 128Mi"
  - name: "Les pods sont répartis sur les deux nœuds de travail"
    run: |-
      kubectl -n memo get pods -l app=memo -o jsonpath='{range .items[*]}{.spec.nodeName}{"\n"}{end}' | sort -u | wc -l
    expect:
      equals: "2"
hints:
  - "kubectl -n memo describe pod <nom> montre les événements : c'est le premier réflexe quand un pod ne démarre pas."
  - "La répartition sur deux nœuds vient de la règle topologySpreadConstraints."
---

`~/memo-k8s/manifests/deployment.yaml` :

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: memo
  namespace: memo
  labels:
    app: memo
spec:
  replicas: 2
  selector:
    matchLabels:
      app: memo
  template:
    metadata:
      labels:
        app: memo
    spec:
      enableServiceLinks: false   # voir le piège du chapitre 4
      securityContext:
        runAsNonRoot: true
        runAsUser: 10001
      topologySpreadConstraints:
        - maxSkew: 1
          topologyKey: kubernetes.io/hostname
          whenUnsatisfiable: ScheduleAnyway
          labelSelector:
            matchLabels:
              app: memo
      containers:
        - name: memo
          image: memo:1.0.0
          imagePullPolicy: IfNotPresent
          ports:
            - containerPort: 8080
          resources:
            requests:
              cpu: 50m
              memory: 64Mi
            limits:
              memory: 128Mi
          readinessProbe:
            httpGet:
              path: /sante
              port: 8080
            periodSeconds: 5
          livenessProbe:
            httpGet:
              path: /sante
              port: 8080
            initialDelaySeconds: 5
            periodSeconds: 10
          securityContext:
            allowPrivilegeEscalation: false
            capabilities:
              drop: [ALL]
```

```bash
cd ~/memo-k8s
mkdir -p manifests && nano manifests/deployment.yaml
kubectl create namespace memo
kubectl apply -f manifests/deployment.yaml
kubectl -n memo rollout status deployment/memo
kubectl -n memo get deployment,replicaset,pods -o wide
```

L'auto-réparation : supprime un pod et regarde-le revenir.

```bash
kubectl -n memo delete pod "$(kubectl -n memo get pods -l app=memo -o name | head -1 | cut -d/ -f2)"
kubectl -n memo get pods -l app=memo -w        # Ctrl+C quand le nouveau pod est Running
```
