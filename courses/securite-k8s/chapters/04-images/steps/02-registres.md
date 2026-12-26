---
title: N'accepter que les images de l'équipe
points: 45
checks:
  - name: "La politique registres-autorises est prête, en mode Enforce"
    run: |-
      kubectl --context kind-secu get clusterpolicy registres-autorises -o jsonpath='{.status.conditions[?(@.type=="Ready")].status} {.spec.rules[0].validate.failureAction}'
    expect:
      equals: "True Enforce"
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
  - "Dans un motif Kyverno, | sépare des alternatives et * remplace n'importe quelle suite de caractères."
---

La politique, `registres.yaml` : seulement l'image locale de Mémo (chargée dans kind) et le registre de l'équipe sur GitHub (celui du cours CI/CD).

```yaml
apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata:
  name: registres-autorises
spec:
  background: true
  rules:
    - name: registres-de-l-equipe
      match:
        any:
          - resources:
              kinds: [Pod]
              namespaces: [memo]
      validate:
        failureAction: Enforce
        message: "Seules les images des registres de l'équipe sont acceptées (memo locale, ou ghcr.io/coulibaly0586)."
        pattern:
          spec:
            containers:
              - image: "memo:* | ghcr.io/coulibaly0586/*"
```

```bash
kubectl apply -f registres.yaml
kubectl -n memo create deployment essai --image=docker.io/library/nginx:1.29 --dry-run=server   # refusé
kubectl -n memo rollout restart deployment/memo && kubectl -n memo rollout status deployment/memo   # accepté
```

> 💡 Pour aller plus loin, la règle `verifyImages` de Kyverno n'accepte que les images **signées** par la clé (ou l'identité OIDC) de ta CI : l'étape suivante, une fois les images publiées et signées comme dans le cours DevSecOps.
