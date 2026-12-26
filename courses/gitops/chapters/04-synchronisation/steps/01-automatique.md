---
title: Déployer par un commit
points: 40
checks:
  - name: "La synchronisation est automatique, avec prune et selfHeal"
    run: |-
      kubectl --context kind-gitops -n argocd get application memo-staging -o jsonpath='{.spec.syncPolicy.automated.prune} {.spec.syncPolicy.automated.selfHeal}'
    expect:
      equals: "true true"
  - name: "Argo CD a déployé le dernier commit poussé"
    run: |-
      echo "$(kubectl --context kind-gitops -n argocd get application memo-staging -o jsonpath='{.status.sync.revision}') $(git rev-parse origin/main)" | awk '{print ($1 == $2) ? "à jour" : "en retard"}'
    expect:
      equals: "à jour"
  - name: "La staging tourne avec 2 réplicas, comme le demande Git"
    run: |-
      kubectl --context kind-gitops -n memo-staging get deployment memo-staging -o jsonpath='{.status.readyReplicas}'
    expect:
      equals: "2"
hints:
  - "Le Deployment s'appelle comme la release : memo-staging (le nom de l'Application)."
  - "kubectl -n argocd annotate application memo-staging argocd.argoproj.io/refresh=normal --overwrite force une relecture du dépôt."
---

Dans `argocd/memo-staging.yaml`, remplace la section `syncPolicy` par :

```yaml
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
    syncOptions:
      - CreateNamespace=true
```

```bash
kubectl apply -f argocd/memo-staging.yaml
git commit -am "Argo CD : synchronisation automatique de la staging" && git push
```

Maintenant, **un commit suffit** pour déployer. Passe la staging à deux réplicas, dans `charts/memo/values-staging.yaml` :

```yaml
replicaCount: 2

service:
  nodePort: 30081
```

```bash
git commit -am "Staging : deux réplicas" && git push
kubectl -n argocd annotate application memo-staging argocd.argoproj.io/refresh=normal --overwrite   # sinon, jusqu'à 3 min
kubectl -n memo-staging get pods -w        # un deuxième pod apparaît (Ctrl+C)
```
