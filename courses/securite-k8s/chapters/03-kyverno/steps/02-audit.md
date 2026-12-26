---
title: Une règle en Audit, un rapport, une correction
points: 35
checks:
  - name: "La politique exiger-equipe est en mode Audit"
    run: |-
      kubectl --context kind-secu get validatingpolicy exiger-equipe -o jsonpath='{.spec.validationActions[0]}'
    expect:
      equals: "Audit"
  - name: "Mémo porte le label equipe"
    run: |-
      kubectl --context kind-secu -n memo get deployment memo -o jsonpath='{.metadata.labels.equipe}'
    expect:
      matches: "\\S"
  - name: "Le rapport de conformité du namespace memo ne signale plus d'écart sur cette règle"
    run: |-
      kubectl --context kind-secu -n memo get policyreport -o json | python3 -c "import json,sys; r=[x for rep in json.load(sys.stdin)['items'] for x in rep.get('results', []) if x.get('policy', '').endswith('exiger-equipe')]; print(len(r), sum(x['result'] == 'fail' for x in r))"
    expect:
      matches: "^[1-9][0-9]* 0$"
hints:
  - "Les rapports se mettent à jour après chaque modification, et régulièrement en arrière-plan : patiente un peu."
  - "kubectl -n memo get policyreport -o wide résume pass et fail par ressource."
---

Une nouvelle règle d'équipe : chaque Deployment porte un label `equipe`. Comme Mémo ne l'a pas encore, on commence en **Audit**, dans `equipe.yaml` :

```yaml
apiVersion: policies.kyverno.io/v1
kind: ValidatingPolicy
metadata:
  name: exiger-equipe
spec:
  validationActions: [Audit]
  matchConstraints:
    namespaceSelector:
      matchLabels:
        kubernetes.io/metadata.name: memo
    resourceRules:
      - apiGroups: [apps]
        apiVersions: [v1]
        operations: [CREATE, UPDATE]
        resources: [deployments]
  validations:
    - expression: "has(object.metadata.labels) && 'equipe' in object.metadata.labels && object.metadata.labels['equipe'] != ''"
      message: "Chaque Deployment doit indiquer son équipe (label equipe)."
```

```bash
kubectl apply -f equipe.yaml
kubectl -n memo get policyreport -o wide         # FAIL pour le Deployment memo (au bout de quelques secondes)
```

Rien n'a été bloqué : le rapport mesure l'écart. Corrige Mémo : dans `memo.yaml`, ajoute le label sous `metadata.labels` (celui du Deployment, en haut du fichier) :

```yaml
    equipe: plateforme
```

```bash
kubectl apply -f memo.yaml
kubectl -n memo get policyreport -o wide         # PASS
```

Une fois toutes les applications conformes, l'équipe passerait cette règle en `Deny`.
