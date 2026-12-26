---
title: La dérive annulée, l'orphelin supprimé
points: 40
checks:
  - name: "La ConfigMap retirée de Git a été supprimée du cluster (prune)"
    run: |-
      git log --format=%s | grep -c "ConfigMap" && kubectl --context kind-gitops -n memo-staging get configmap memo-staging-annonce --ignore-not-found -o name | wc -l
    expect:
      matches: "^[1-9][0-9]*\\s+0$"
  - name: "La modification manuelle a été annulée : toujours 2 réplicas, et Synced"
    run: |-
      echo "$(kubectl --context kind-gitops -n memo-staging get deployment memo-staging -o jsonpath='{.spec.replicas}') $(kubectl --context kind-gitops -n argocd get application memo-staging -o jsonpath='{.status.sync.status}')"
    expect:
      equals: "2 Synced"
hints:
  - "Un kubectl scale ne laisse aucune trace dans Git : selfHeal le considère comme une dérive."
  - "Sans prune: true, la ConfigMap retirée de Git resterait dans le cluster, orpheline."
---

**La dérive.** Quelqu'un « dépanne » la staging à la main :

```bash
kubectl -n memo-staging scale deployment memo-staging --replicas=5
kubectl -n memo-staging get deployment memo-staging -w     # 5… puis de nouveau 2, en quelques secondes (Ctrl+C)
```

Argo CD a vu l'écart avec Git et l'a annulé (`selfHeal`). L'historique de l'Application le montre (onglet *History and rollback*, ou `kubectl -n argocd get application memo-staging -o jsonpath='{.status.history}'`).

**L'orphelin.** Ajoute une ConfigMap au chart, `charts/memo/templates/annonce.yaml` :

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: {{ .Release.Name }}-annonce
data:
  message: "Mémo est géré par Argo CD : toute modification passe par Git."
```

```bash
git add charts && git commit -m "Chart : une ConfigMap d'annonce" && git push
kubectl -n argocd annotate application memo-staging argocd.argoproj.io/refresh=normal --overwrite
kubectl -n memo-staging get configmap                       # memo-staging-annonce est apparue
```

Puis retire-la de Git :

```bash
git rm charts/memo/templates/annonce.yaml
git commit -m "Chart : retrait de la ConfigMap d'annonce" && git push
kubectl -n argocd annotate application memo-staging argocd.argoproj.io/refresh=normal --overwrite
kubectl -n memo-staging get configmap                       # supprimée du cluster (prune)
```
