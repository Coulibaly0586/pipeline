---
title: Donner un volume à Mémo
points: 45
checks:
  - name: "Le PVC memo-data est lié à un volume (Bound)"
    run: |-
      kubectl -n memo get pvc memo-data -o jsonpath='{.status.phase}'
    expect:
      equals: "Bound"
  - name: "Le Deployment monte le volume sur /data, avec la stratégie Recreate"
    run: |-
      kubectl -n memo get deployment memo -o jsonpath='{.spec.template.spec.containers[0].volumeMounts[0].mountPath} {.spec.strategy.type} {.spec.replicas}'
    expect:
      equals: "/data Recreate 1"
  - name: "Un pod disponible"
    run: |-
      kubectl -n memo get deployment memo -o jsonpath='{.status.availableReplicas}'
    expect:
      equals: "1"
hints:
  - "PVC en Pending : avec la StorageClass standard de kind, il se lie au premier pod qui l'utilise (WaitForFirstConsumer)."
---

`~/memo-k8s/manifests/pvc.yaml` :

```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: memo-data
  namespace: memo
spec:
  accessModes: [ReadWriteOnce]
  storageClassName: standard
  resources:
    requests:
      storage: 1Gi
```

Dans `manifests/deployment.yaml` : passe `replicas` à **1**, ajoute la stratégie sous `spec:`, et le volume.

```yaml
spec:
  replicas: 1
  strategy:
    type: Recreate
```

Au niveau de `containers:` (dans `template.spec`) :

```yaml
      volumes:
        - name: donnees
          persistentVolumeClaim:
            claimName: memo-data
```

Et dans le conteneur `memo` :

```yaml
          volumeMounts:
            - name: donnees
              mountPath: /data
```

```bash
cd ~/memo-k8s
nano manifests/pvc.yaml && kubectl apply -f manifests/pvc.yaml
nano manifests/deployment.yaml && kubectl apply -f manifests/deployment.yaml
kubectl -n memo rollout status deployment/memo
kubectl -n memo get pvc,pv
```
