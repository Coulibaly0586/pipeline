---
title: Plus de jeton dans le pod de Mémo
points: 40
checks:
  - name: "Mémo a son propre compte de service, sans montage automatique du jeton"
    run: |-
      echo "$(kubectl --context kind-secu -n memo get deployment memo -o jsonpath='{.spec.template.spec.serviceAccountName}') $(kubectl --context kind-secu -n memo get serviceaccount memo -o jsonpath='{.automountServiceAccountToken}')"
    expect:
      equals: "memo false"
  - name: "Aucun jeton n'est monté dans le pod"
    run: |-
      kubectl --context kind-secu -n memo exec deploy/memo -- python3 -c "import os; print(os.path.exists('/var/run/secrets/kubernetes.io/serviceaccount/token'))"
    expect:
      equals: "False"
hints:
  - "automountServiceAccountToken se règle sur le ServiceAccount, ou sur le pod (spec.template.spec)."
  - "Un nouveau pod est nécessaire : kubectl apply relance le déploiement si son modèle change."
---

D'abord, constate le problème : le pod actuel a un jeton, et il permet de parler à l'API.

```bash
kubectl -n memo exec deploy/memo -- ls /var/run/secrets/kubernetes.io/serviceaccount/
kubectl -n memo exec deploy/memo -- python3 -c "print(open('/var/run/secrets/kubernetes.io/serviceaccount/token').read()[:40], '…')"
```

Un compte de service dédié, sans jeton monté, `compte.yaml` :

```yaml
apiVersion: v1
kind: ServiceAccount
metadata:
  name: memo
  namespace: memo
automountServiceAccountToken: false
```

Dans `memo.yaml`, ajoute sous `enableServiceLinks: false` (dans `spec.template.spec`) :

```yaml
      serviceAccountName: memo
```

```bash
kubectl apply -f compte.yaml -f memo.yaml
kubectl -n memo rollout status deployment/memo
kubectl -n memo exec deploy/memo -- ls /var/run/secrets/kubernetes.io/serviceaccount/   # n'existe plus
```
