---
title: Une mise à jour cassée, puis le retour arrière
points: 50
checks:
  - name: "L'historique montre une révision en échec, puis un retour arrière"
    run: |-
      helm --kube-context kind-gitops history memo -n memo -o json | python3 -c "import json,sys; h=json.load(sys.stdin); print('failed' if any(r['status']=='failed' for r in h) else '-', 'rollback' if any('Rollback' in r['description'] for r in h) else '-')"
    expect:
      equals: "failed rollback"
  - name: "La révision actuelle est déployée, avec 2 réplicas prêts"
    run: |-
      echo "$(helm --kube-context kind-gitops status memo -n memo -o json | python3 -c "import json,sys; print(json.load(sys.stdin)['info']['status'])") $(kubectl --context kind-gitops -n memo get deployment memo -o jsonpath='{.status.readyReplicas}')"
    expect:
      equals: "deployed 2"
  - name: "Mémo répond toujours"
    run: |-
      curl -s http://127.0.0.1:8090/sante
    expect:
      contains: "\"statut\": \"ok\""
hints:
  - "helm history memo -n memo : chaque ligne est une révision, avec son statut."
  - "helm rollback memo <révision> -n memo revient à une révision précise."
---

Une mise à jour normale : deux réplicas.

```bash
helm upgrade memo charts/memo -n memo --set replicaCount=2 --wait --timeout 2m
helm history memo -n memo
kubectl -n memo get pods
```

Puis une mise à jour **cassée** : une image qui n'existe pas. `--wait` fait attendre Helm, qui finit par marquer la révision en échec.

```bash
helm upgrade memo charts/memo -n memo --set replicaCount=2 --set image.tag=9.9.9 --wait --timeout 60s
helm history memo -n memo                     # la dernière révision : failed
kubectl -n memo get pods                      # un pod en ErrImageNeverPull / ImagePullBackOff
curl -s http://127.0.0.1:8090/sante           # toujours servi par les anciens pods
```

Reviens à la révision précédente, celle qui marchait :

```bash
helm rollback memo 2 -n memo --wait
helm history memo -n memo                     # une nouvelle révision : « Rollback to 2 »
kubectl -n memo get pods
```

> 💡 Les anciens pods ont continué de servir pendant la mise à jour ratée : la stratégie *RollingUpdate* ne retire un ancien pod que quand un nouveau est prêt.
