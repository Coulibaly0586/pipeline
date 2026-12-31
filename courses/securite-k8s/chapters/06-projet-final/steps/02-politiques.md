---
title: La politique et le réseau
points: 35
checks:
  - name: "La politique paiement-lecture-seule est prête, en mode Deny"
    run: |-
      kubectl --context kind-secu get validatingpolicy paiement-lecture-seule -o jsonpath='{.status.conditionStatus.ready} {.spec.validationActions[0]}'
    expect:
      equals: "true Deny"
  - name: "Un Deployment sans système de fichiers en lecture seule est refusé dans paiement (dry-run)"
    run: |-
      kubectl --context kind-secu -n paiement create deployment essai --image=memo:2.0.0 --dry-run=server -o name 2>&1
    expect:
      contains: "paiement-lecture-seule"
  - name: "La politique ne touche pas au namespace memo"
    run: |-
      kubectl --context kind-secu get validatingpolicy paiement-lecture-seule -o jsonpath='{.spec.matchConstraints.namespaceSelector.matchLabels.kubernetes\.io/metadata\.name}'
    expect:
      equals: "paiement"
  - name: "Un pod d'un autre namespace ne joint pas le Service paiement"
    run: |-
      kubectl --context kind-secu -n default delete pod intrus-paiement --ignore-not-found > /dev/null 2>&1; kubectl --context kind-secu -n default run intrus-paiement --restart=Never --image=busybox:1.37 -- sh -c 'wget -qO- -T 4 http://paiement.paiement.svc.cluster.local/sante > /dev/null 2>&1 && echo joignable || echo bloque' > /dev/null && kubectl --context kind-secu -n default wait --for=jsonpath='{.status.phase}'=Succeeded pod/intrus-paiement --timeout=3m > /dev/null 2>&1; kubectl --context kind-secu -n default logs intrus-paiement; kubectl --context kind-secu -n default delete pod intrus-paiement --wait=false > /dev/null 2>&1
    expect:
      equals: "bloque"
hints:
  - "La politique ressemble à exiger-limites (chapitre 3) : matchConstraints sur le namespace paiement, autogen pour les Deployments, une expression CEL sur securityContext.readOnlyRootFilesystem."
  - "has() avant de lire un champ facultatif : has(c.securityContext) && has(c.securityContext.readOnlyRootFilesystem) && …"
  - "La NetworkPolicy : podSelector vide (tous les pods), et un from qui ne laisse entrer que les pods du même namespace (podSelector: {})."
---

**Ce qui est attendu :**

- une **ValidatingPolicy** Kyverno **`paiement-lecture-seule`**, en mode `Deny`, limitée au namespace `paiement`, qui refuse tout conteneur sans `readOnlyRootFilesystem: true` (Deployments compris) ;
- une **NetworkPolicy** dans `paiement` : rien n'entre, sauf depuis les pods du namespace lui-même.
