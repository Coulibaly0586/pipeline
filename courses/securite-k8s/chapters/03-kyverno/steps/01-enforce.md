---
title: Kyverno, et deux règles qui refusent
points: 45
checks:
  - name: "Kyverno 1.20.0 tourne"
    run: |-
      kubectl --context kind-secu -n kyverno get deployment kyverno-admission-controller -o jsonpath='{.spec.template.spec.containers[0].image}{" "}{.status.readyReplicas}'
    expect:
      matches: "kyverno:v1\\.20\\.0 1$"
  - name: "Les deux politiques sont prêtes"
    run: |-
      kubectl --context kind-secu get clusterpolicy interdire-latest exiger-limites -o jsonpath='{range .items[*]}{.status.conditions[?(@.type=="Ready")].status} {end}'
    expect:
      equals: "True True"
  - name: "Un Deployment avec une image latest est refusé (dry-run)"
    run: |-
      kubectl --context kind-secu -n memo create deployment essai --image=memo:latest --dry-run=server -o name 2>&1
    expect:
      contains: "tag explicite"
  - name: "Un Deployment sans limites de ressources est refusé (dry-run)"
    run: |-
      kubectl --context kind-secu -n memo create deployment essai --image=memo:2.0.0 --dry-run=server -o name 2>&1
    expect:
      contains: "limites de ressources"
hints:
  - "kubectl create (et non apply) : les définitions de ressources de Kyverno sont trop grosses pour apply côté client."
  - "Status Ready=False : kubectl describe clusterpolicy … donne la raison."
---

Installe Kyverno, en version fixe :

```bash
kubectl create -f https://github.com/kyverno/kyverno/releases/download/v1.20.0/install.yaml
kubectl -n kyverno wait --for=condition=Available deployment --all --timeout=5m
```

Deux règles, dans `politiques.yaml` : pas d'image `latest`, et des limites de ressources sur chaque conteneur. Elles visent les namespaces des applications, jamais ceux du système.

```yaml
apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata:
  name: interdire-latest
spec:
  background: true
  rules:
    - name: tag-explicite
      match:
        any:
          - resources:
              kinds: [Pod]
              namespaces: [memo]
      validate:
        failureAction: Enforce
        message: "L'image doit avoir un tag explicite, autre que latest."
        pattern:
          spec:
            containers:
              - image: "!*:latest & *:*"
---
apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata:
  name: exiger-limites
spec:
  background: true
  rules:
    - name: requests-et-limits
      match:
        any:
          - resources:
              kinds: [Pod]
              namespaces: [memo]
      validate:
        failureAction: Enforce
        message: "Chaque conteneur doit déclarer ses limites de ressources (requests cpu et mémoire, limits mémoire)."
        pattern:
          spec:
            containers:
              - resources:
                  requests:
                    cpu: "?*"
                    memory: "?*"
                  limits:
                    memory: "?*"
```

```bash
kubectl apply -f politiques.yaml
kubectl get clusterpolicy
kubectl -n memo create deployment essai --image=memo:latest --dry-run=server   # refusé : tag latest
kubectl -n memo create deployment essai --image=memo:2.0.0 --dry-run=server    # refusé : pas de limites
kubectl -n memo get pods                                                       # Mémo, conforme, tourne toujours
```

> 💡 On teste avec un **Deployment** : un pod de test (`kubectl run`) serait refusé d'abord par Pod Security, qui passe avant Kyverno, et on ne verrait jamais le message de Kyverno. Pour un Deployment, Pod Security se contente d'avertir ; Kyverno, grâce aux règles générées pour les Deployments, le refuse avec son propre message.
