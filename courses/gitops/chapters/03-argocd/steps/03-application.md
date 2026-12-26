---
title: La première Application, synchronisée à la main
points: 30
checks:
  - name: "L'Application memo-staging lit le chart dans le dépôt"
    run: |-
      kubectl --context kind-gitops -n argocd get application memo-staging -o jsonpath='{.spec.source.repoURL} {.spec.source.path} {.spec.source.helm.valueFiles[0]}'
    expect:
      equals: "ssh://git@depot-git/srv/git/memo.git charts/memo values-staging.yaml"
  - name: "Elle est synchronisée et en bonne santé"
    run: |-
      kubectl --context kind-gitops -n argocd get application memo-staging -o jsonpath='{.status.sync.status} {.status.health.status}'
    expect:
      equals: "Synced Healthy"
  - name: "Mémo en staging répond sur le port 8091"
    run: |-
      curl -s http://127.0.0.1:8091/sante
    expect:
      contains: "\"statut\": \"ok\""
hints:
  - "OutOfSync juste après la création : c'est normal, il faut synchroniser (bouton Sync, ou l'opération ci-dessous)."
  - "Une erreur d'accès au dépôt apparaît dans .status.conditions de l'Application."
---

L'Application, dans `argocd/memo-staging.yaml` (versionnée elle aussi) :

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: memo-staging
  namespace: argocd
spec:
  project: default
  source:
    repoURL: ssh://git@depot-git/srv/git/memo.git
    targetRevision: main
    path: charts/memo
    helm:
      valueFiles:
        - values-staging.yaml
  destination:
    server: https://kubernetes.default.svc
    namespace: memo-staging
  syncPolicy:
    syncOptions:
      - CreateNamespace=true
```

```bash
mkdir -p argocd
kubectl apply -f argocd/memo-staging.yaml
kubectl -n argocd get application memo-staging     # OutOfSync : rien n'est encore déployé
```

Argo CD a lu le dépôt et voit l'écart. Synchronise : bouton **Sync** dans l'interface, ou en demandant une opération à l'Application. Une opération lancée ainsi ne reprend pas les options de l'Application : on y redonne `CreateNamespace=true`, sinon le namespace `memo-staging` manque.

```bash
kubectl -n argocd patch application memo-staging --type merge -p '{"operation": {"initiatedBy": {"username": "eleve"}, "sync": {"revision": "main", "syncOptions": ["CreateNamespace=true"]}}}'
kubectl -n argocd get application memo-staging -w     # jusqu'à Synced et Healthy (Ctrl+C)
curl -s http://127.0.0.1:8091/sante
```

Versionne l'Application avec le reste :

```bash
git add argocd && git commit -m "Argo CD : l'Application de staging" && git push
```
