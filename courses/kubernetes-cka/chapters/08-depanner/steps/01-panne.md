---
title: Diagnostiquer un déploiement cassé
points: 40
checks:
  - name: "rapports/diagnostic.txt contient les événements de la première panne"
    run: |-
      grep -cE "ErrImagePull|ImagePullBackOff|Failed to pull image" rapports/diagnostic.txt
    expect:
      gt: 0
  - name: "Il contient aussi la seconde panne : la sonde de disponibilité échoue"
    run: |-
      grep -c "Readiness probe failed" rapports/diagnostic.txt
    expect:
      gt: 0
hints:
  - "Les événements sont en bas de kubectl describe pod : lis toujours la section Events."
  - "La seconde panne n'apparaît qu'une fois la première corrigée."
---

Un collègue a déployé une copie de Mémo, et « ça ne marche pas ». Applique son manifeste, `~/memo-k8s/manifests/memo-casse.yaml` :

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: memo-casse
  namespace: memo
spec:
  replicas: 1
  selector:
    matchLabels:
      app: memo-casse
  template:
    metadata:
      labels:
        app: memo-casse
    spec:
      enableServiceLinks: false
      containers:
        - name: memo
          image: memo:1.1
          imagePullPolicy: IfNotPresent
          readinessProbe:
            httpGet:
              path: /sante
              port: 8000
            periodSeconds: 5
```

```bash
cd ~/memo-k8s
nano manifests/memo-casse.yaml
kubectl apply -f manifests/memo-casse.yaml
sleep 15
kubectl -n memo get pods -l app=memo-casse
kubectl -n memo describe pod -l app=memo-casse | tee rapports/diagnostic.txt | tail -15
```

**Première panne** : l'étiquette `memo:1.1` n'existe pas (c'est `memo:1.1.0`). Corrige-la dans le fichier, applique, attends, puis observe de nouveau :

```bash
nano manifests/memo-casse.yaml           # image: memo:1.1.0
kubectl apply -f manifests/memo-casse.yaml
sleep 45                                 # le temps que la sonde échoue plusieurs fois
kubectl -n memo get pods -l app=memo-casse          # Running, mais 0/1 READY
kubectl -n memo describe pod -l app=memo-casse | tee -a rapports/diagnostic.txt | tail -10
kubectl -n memo get events --field-selector reason=Unhealthy | tee -a rapports/diagnostic.txt   # la chronologie des échecs de sonde
```
