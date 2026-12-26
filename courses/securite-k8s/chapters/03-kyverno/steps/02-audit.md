---
title: Une règle en Audit, un rapport, une correction
points: 35
checks:
  - name: "La politique exiger-equipe est en mode Audit"
    run: |-
      kubectl --context kind-secu get clusterpolicy exiger-equipe -o jsonpath='{.spec.rules[0].validate.failureAction}'
    expect:
      equals: "Audit"
  - name: "Mémo porte le label equipe"
    run: |-
      kubectl --context kind-secu -n memo get deployment memo -o jsonpath='{.metadata.labels.equipe}'
    expect:
      matches: "\\S"
  - name: "Le rapport de conformité du namespace memo ne signale plus d'écart sur cette règle"
    run: |-
      kubectl --context kind-secu -n memo get policyreport -o json | python3 -c "import json,sys; r=[x for rep in json.load(sys.stdin)['items'] for x in rep.get('results', []) if x.get('policy') == 'exiger-equipe']; print(len(r), sum(x['result'] == 'fail' for x in r))"
    expect:
      matches: "^[1-9][0-9]* 0$"
hints:
  - "Les rapports se mettent à jour après chaque modification, et toutes les heures en arrière-plan : patiente un peu."
  - "kubectl -n memo get policyreport -o wide résume pass et fail par ressource."
---

Une nouvelle règle d'équipe : chaque Deployment porte un label `equipe`. Comme Mémo ne l'a pas encore, on commence en **Audit**, dans `equipe.yaml` :

```yaml
apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata:
  name: exiger-equipe
spec:
  background: true
  rules:
    - name: label-equipe
      match:
        any:
          - resources:
              kinds: [Deployment]
              namespaces: [memo]
      validate:
        failureAction: Audit
        message: "Chaque Deployment doit indiquer son équipe (label equipe)."
        pattern:
          metadata:
            labels:
              equipe: "?*"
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

Une fois toutes les applications conformes, l'équipe passerait cette règle en `Enforce`.
