---
title: Mémo durci, accepté par restricted
points: 45
checks:
  - name: "Mémo tourne dans le namespace restricted"
    run: |-
      kubectl --context kind-secu -n memo get deployment memo -o jsonpath='{.status.readyReplicas}'
    expect:
      equals: "1"
  - name: "Son conteneur est verrouillé (non-root, sans élévation, sans capacités, seccomp)"
    run: |-
      kubectl --context kind-secu -n memo get deployment memo -o jsonpath='{.spec.template.spec.securityContext.runAsNonRoot} {.spec.template.spec.securityContext.seccompProfile.type} {.spec.template.spec.containers[0].securityContext.allowPrivilegeEscalation} {.spec.template.spec.containers[0].securityContext.capabilities.drop[0]}'
    expect:
      equals: "true RuntimeDefault false ALL"
  - name: "Son système de fichiers est en lecture seule : impossible d'y déposer un fichier"
    run: |-
      kubectl --context kind-secu -n memo exec deploy/memo -- python3 -c "open('/app/pirate', 'w')" 2>&1
    expect:
      contains: "Read-only file system"
  - name: "Mémo peut écrire ses notes dans un volume dédié"
    run: |-
      kubectl --context kind-secu -n memo exec deploy/memo -- python3 -c "import os; print(os.access('/app/data', os.W_OK), os.access('/app', os.W_OK))"
    expect:
      equals: "True False"
hints:
  - "kubectl describe replicaset -n memo montre pourquoi un pod est refusé par Pod Security."
  - "Avec readOnlyRootFilesystem, chaque dossier où l'application écrit doit être un volume."
---

Le Deployment, `memo.yaml` : chaque réglage exigé par *restricted*, plus le système de fichiers en lecture seule. Mémo écrit ses notes dans `/app/data`, qui devient un volume `emptyDir`.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: memo
  namespace: memo
  labels:
    app.kubernetes.io/name: memo
spec:
  replicas: 1
  selector:
    matchLabels:
      app.kubernetes.io/name: memo
  template:
    metadata:
      labels:
        app.kubernetes.io/name: memo
    spec:
      enableServiceLinks: false
      securityContext:
        runAsNonRoot: true
        runAsUser: 10001
        runAsGroup: 10001
        fsGroup: 10001
        seccompProfile:
          type: RuntimeDefault
      containers:
        - name: memo
          image: memo:2.0.0
          imagePullPolicy: IfNotPresent
          ports:
            - containerPort: 8080
          securityContext:
            allowPrivilegeEscalation: false
            readOnlyRootFilesystem: true
            capabilities:
              drop: ["ALL"]
          resources:
            requests:
              cpu: 50m
              memory: 32Mi
            limits:
              memory: 64Mi
          volumeMounts:
            - name: donnees
              mountPath: /app/data
      volumes:
        - name: donnees
          emptyDir: {}
```

```bash
kubectl apply --dry-run=server -f memo.yaml      # accepté
kubectl apply -f memo.yaml
kubectl -n memo rollout status deployment/memo
kubectl -n memo exec deploy/memo -- id           # uid=10001, pas root
kubectl -n memo exec deploy/memo -- python3 -c "open('/app/pirate', 'w')"   # Read-only file system
```
