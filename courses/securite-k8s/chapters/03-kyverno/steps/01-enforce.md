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
      kubectl --context kind-secu get validatingpolicy interdire-latest exiger-limites -o jsonpath='{range .items[*]}{.status.conditionStatus.ready} {end}'
    expect:
      equals: "true true"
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
  - "« failed calling webhook … connection refused » : Kyverno démarre encore, réessaie dans quelques secondes."
  - "Politique pas prête : kubectl describe validatingpolicy … donne la raison (souvent une erreur dans l'expression CEL)."
---

Installe Kyverno, en version fixe :

```bash
kubectl create -f https://github.com/kyverno/kyverno/releases/download/v1.20.0/install.yaml
kubectl -n kyverno wait --for=condition=Available deployment --all --timeout=5m
```

Deux règles, dans `politiques.yaml` : pas d'image `latest` (ni d'image sans tag), et des limites de ressources sur chaque conteneur. Elles ne visent que le namespace `memo`, jamais ceux du système, et s'appliquent aussi aux Deployments (`autogen`).

```yaml
apiVersion: policies.kyverno.io/v1
kind: ValidatingPolicy
metadata:
  name: interdire-latest
spec:
  validationActions: [Deny]
  matchConstraints:
    namespaceSelector:
      matchLabels:
        kubernetes.io/metadata.name: memo
    resourceRules:
      - apiGroups: [""]
        apiVersions: [v1]
        operations: [CREATE, UPDATE]
        resources: [pods]
  autogen:
    podControllers:
      controllers: [deployments]
  validations:
    - expression: "object.spec.containers.all(c, c.image.contains(':') && !c.image.endsWith(':latest'))"
      message: "L'image doit avoir un tag explicite, autre que latest."
---
apiVersion: policies.kyverno.io/v1
kind: ValidatingPolicy
metadata:
  name: exiger-limites
spec:
  validationActions: [Deny]
  matchConstraints:
    namespaceSelector:
      matchLabels:
        kubernetes.io/metadata.name: memo
    resourceRules:
      - apiGroups: [""]
        apiVersions: [v1]
        operations: [CREATE, UPDATE]
        resources: [pods]
  autogen:
    podControllers:
      controllers: [deployments]
  validations:
    - expression: >-
        object.spec.containers.all(c, has(c.resources) && has(c.resources.requests) && has(c.resources.limits)
        && 'cpu' in c.resources.requests && 'memory' in c.resources.requests
        && 'memory' in c.resources.limits)
      message: "Chaque conteneur doit déclarer ses limites de ressources (requests cpu et mémoire, limits mémoire)."
```

```bash
# Juste après l'installation, le webhook de Kyverno peut refuser la connexion quelques secondes : on réessaie
until kubectl apply -f politiques.yaml; do sleep 5; done
kubectl get validatingpolicy                                                   # READY : true
kubectl -n memo create deployment essai --image=memo:latest --dry-run=server   # refusé : tag latest
kubectl -n memo create deployment essai --image=memo:2.0.0 --dry-run=server    # refusé : pas de limites
kubectl -n memo get pods                                                       # Mémo, conforme, tourne toujours
```

> 💡 On teste avec un **Deployment** : un pod de test (`kubectl run`) serait refusé d'abord par Pod Security, qui passe avant Kyverno, et on ne verrait jamais le message de Kyverno. Pour un Deployment, Pod Security se contente d'avertir ; Kyverno, grâce à `autogen`, le refuse avec son propre message.
