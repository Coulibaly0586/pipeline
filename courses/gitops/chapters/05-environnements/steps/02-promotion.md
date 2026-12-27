---
title: Promouvoir la version 2.1.0, puis revenir en arrière
points: 50
checks:
  - name: "La staging affiche la version 2.1.0"
    run: |-
      curl -s http://127.0.0.1:8091/sante
    expect:
      contains: "\"version\": \"2.1.0\""
  - name: "La promotion en production a été annulée par un git revert"
    run: |-
      git log --format=%s -- charts/memo/values-prod.yaml | grep -c '^Revert "Production : version 2.1.0"'
    expect:
      equals: "1"
  - name: "La production affiche la version décrite dans Git (revenue à 2.0.0)"
    run: |-
      echo "$(curl -s http://127.0.0.1:8092/sante | python3 -c "import json,sys; print(json.load(sys.stdin)['version'])") $(kubectl --context kind-gitops -n argocd get application memo-prod -o jsonpath='{.status.sync.status}')"
    expect:
      equals: "2.0.0 Synced"
hints:
  - "La version vient de la valeur version du chart, passée à Mémo par la variable MEMO_VERSION."
  - "git revert <commit> crée un commit qui annule le commit donné ; git log --oneline pour trouver lequel."
---

**1. En staging d'abord.** Ajoute à la fin de `charts/memo/values-staging.yaml` :

```yaml
version: "2.1.0"
```

```bash
git commit -am "Staging : version 2.1.0" && git push
kubectl -n argocd annotate application memo-staging argocd.argoproj.io/refresh=normal --overwrite
kubectl -n memo-staging rollout status deployment/memo-staging
curl -s http://127.0.0.1:8091/sante           # "version": "2.1.0"
```

**2. Puis en production**, une fois la staging vérifiée. Ajoute la même ligne à la fin de `charts/memo/values-prod.yaml` :

```yaml
version: "2.1.0"
```

```bash
git commit -am "Production : version 2.1.0" && git push
kubectl -n argocd annotate application memo-prod argocd.argoproj.io/refresh=normal --overwrite
kubectl -n memo-prod rollout status deployment/memo-prod
curl -s http://127.0.0.1:8092/sante           # "version": "2.1.0"
```

**3. Incident en production** (imaginons une régression) : on revient en arrière, **par Git** :

```bash
git revert --no-edit HEAD                     # annule le commit « Production : version 2.1.0 »
git push
kubectl -n argocd annotate application memo-prod argocd.argoproj.io/refresh=normal --overwrite
kubectl -n memo-prod rollout status deployment/memo-prod
curl -s http://127.0.0.1:8092/sante           # de nouveau "version": "2.0.0"
git log --oneline -5                          # la promotion et son annulation, tracées
```

La staging garde la 2.1.0, pour qu'on y corrige la régression avant une nouvelle promotion. Tout l'historique des déploiements est dans `git log` : c'est GitOps. Reste le **projet final** : une application par équipe, générée.
