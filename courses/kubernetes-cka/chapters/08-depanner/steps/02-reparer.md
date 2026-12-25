---
title: Réparer la seconde panne
points: 40
checks:
  - name: "memo-casse est enfin disponible"
    run: |-
      kubectl -n memo get deployment memo-casse -o jsonpath='{.status.availableReplicas}'
    expect:
      equals: "1"
  - name: "La sonde interroge le bon port (8080)"
    run: |-
      kubectl -n memo get deployment memo-casse -o jsonpath='{.spec.template.spec.containers[0].readinessProbe.httpGet.port}'
    expect:
      equals: "8080"
hints:
  - "Mémo écoute sur 8080 dans le conteneur (MEMO_PORT de l'image) : la sonde visait 8000."
---

**Seconde panne** : le pod tourne, mais n'est jamais prêt. Les événements disent `Readiness probe failed: … connect: connection refused` sur le port **8000**, alors que Mémo écoute sur **8080**. Vérifie-le de l'intérieur :

```bash
kubectl -n memo exec deploy/memo-casse -- python -c "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:8080/sante').read())"
nano manifests/memo-casse.yaml           # port: 8080
kubectl apply -f manifests/memo-casse.yaml
kubectl -n memo rollout status deployment/memo-casse
kubectl -n memo get pods -l app=memo-casse          # 1/1 READY
```

✔️ **Fin du cours Kubernetes.** Mémo tourne sur un cluster à trois nœuds : déployé avec sondes et limites, publié par la Gateway API, configuré par ConfigMap et Secret, persistant, mis à jour et restauré en une commande, isolé par RBAC et NetworkPolicy. Et tu sais diagnostiquer quand ça casse. Quand tu as fini : `kind delete cluster --name memo`.
