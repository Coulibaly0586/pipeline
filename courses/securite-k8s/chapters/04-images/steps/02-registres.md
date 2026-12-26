---
title: N'accepter que les images de l'équipe
points: 45
checks:
  - name: "La politique registres-autorises est prête, en mode Deny"
    run: |-
      kubectl --context kind-secu get validatingpolicy registres-autorises -o jsonpath='{.status.conditionStatus.ready} {.spec.validationActions[0]}'
    expect:
      equals: "true Deny"
  - name: "Une image d'un registre inconnu est refusée (dry-run)"
    run: |-
      kubectl --context kind-secu -n memo create deployment essai --image=docker.io/library/nginx:1.29 --dry-run=server -o name 2>&1
    expect:
      contains: "registres de l'équipe"
  - name: "Mémo, dont l'image est autorisée, tourne toujours"
    run: |-
      kubectl --context kind-secu -n memo get deployment memo -o jsonpath='{.status.readyReplicas}'
    expect:
      equals: "1"
hints:
  - "En CEL, || est le « ou » logique, et startsWith teste le début d'une chaîne."
---

La politique, `registres.yaml` : seulement l'image locale de Mémo (chargée dans kind) et le registre de l'équipe sur GitHub (celui du cours CI/CD).

```yaml
apiVersion: policies.kyverno.io/v1
kind: ValidatingPolicy
metadata:
  name: registres-autorises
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
    - expression: "object.spec.containers.all(c, c.image.startsWith('memo:') || c.image.startsWith('ghcr.io/coulibaly0586/'))"
      message: "Seules les images des registres de l'équipe sont acceptées (memo locale, ou ghcr.io/coulibaly0586)."
```

```bash
kubectl apply -f registres.yaml
kubectl -n memo create deployment essai --image=docker.io/library/nginx:1.29 --dry-run=server   # refusé
kubectl -n memo rollout restart deployment/memo && kubectl -n memo rollout status deployment/memo   # accepté
```

> 💡 Pour aller plus loin, une `ImageValidatingPolicy` de Kyverno n'accepte que les images **signées** par la clé (ou l'identité OIDC) de ta CI : l'étape suivante, une fois les images publiées et signées comme dans le cours DevSecOps.
