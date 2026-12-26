---
title: La production, à côté de la staging
points: 30
checks:
  - name: "L'Application memo-prod est synchronisée et en bonne santé"
    run: |-
      kubectl --context kind-gitops -n argocd get application memo-prod -o jsonpath='{.status.sync.status} {.status.health.status} {.spec.source.helm.valueFiles[0]}'
    expect:
      equals: "Synced Healthy values-prod.yaml"
  - name: "La production tourne avec 2 réplicas prêts, sur le port 8092"
    run: |-
      echo "$(kubectl --context kind-gitops -n memo-prod get deployment memo-prod -o jsonpath='{.status.readyReplicas}') $(curl -s http://127.0.0.1:8092/sante | grep -c '"statut": "ok"')"
    expect:
      equals: "2 1"
hints:
  - "Copie l'Application de staging : seuls le nom, le fichier de valeurs et le namespace changent."
---

L'Application de production, `argocd/memo-prod.yaml` : le même chart, avec les valeurs de production.

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: memo-prod
  namespace: argocd
spec:
  project: default
  source:
    repoURL: ssh://git@depot-git/srv/git/memo.git
    targetRevision: main
    path: charts/memo
    helm:
      valueFiles:
        - values-prod.yaml
  destination:
    server: https://kubernetes.default.svc
    namespace: memo-prod
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
    syncOptions:
      - CreateNamespace=true
```

```bash
kubectl apply -f argocd/memo-prod.yaml
git add argocd && git commit -m "Argo CD : l'Application de production" && git push
kubectl -n argocd get applications            # memo-staging et memo-prod
curl -s http://127.0.0.1:8091/sante           # staging
curl -s http://127.0.0.1:8092/sante           # production
```
