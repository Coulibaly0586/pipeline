---
title: Le namespace et l'application
points: 35
checks:
  - name: "Le namespace paiement impose le niveau restricted"
    run: |-
      kubectl --context kind-secu get namespace paiement -o jsonpath='{.metadata.labels.pod-security\.kubernetes\.io/enforce}'
    expect:
      equals: "restricted"
  - name: "Le Deployment paiement tourne, avec son propre compte de service"
    run: |-
      kubectl --context kind-secu -n paiement get deployment paiement -o jsonpath='{.status.readyReplicas} {.spec.template.spec.serviceAccountName}'
    expect:
      equals: "1 paiement"
  - name: "Son conteneur est verrouillé : lecture seule, sans élévation, sans capacités"
    run: |-
      kubectl --context kind-secu -n paiement get deployment paiement -o jsonpath='{.spec.template.spec.containers[0].securityContext.readOnlyRootFilesystem} {.spec.template.spec.containers[0].securityContext.allowPrivilegeEscalation} {.spec.template.spec.containers[0].securityContext.capabilities.drop[0]}'
    expect:
      equals: "true false ALL"
  - name: "Aucun jeton de compte de service n'est monté dans le pod"
    run: |-
      kubectl --context kind-secu -n paiement exec deploy/paiement -- python3 -c "import os; print(os.path.exists('/var/run/secrets/kubernetes.io/serviceaccount/token'))"
    expect:
      equals: "False"
  - name: "Mémo répond par le Service paiement, depuis le namespace lui-même"
    run: |-
      kubectl --context kind-secu -n paiement exec deploy/paiement -- python3 -c "import urllib.request; print(urllib.request.urlopen('http://paiement/sante', timeout=5).status)"
    expect:
      equals: "200"
hints:
  - "Le Mémo durci du chapitre 1 est le modèle : securityContext du pod et du conteneur, volume emptyDir sur /app/data."
  - "automountServiceAccountToken: false sur le compte de service (chapitre 2)."
  - "enableServiceLinks: false : sinon un Service nommé comme l'application peut écraser son port (cours GitOps)."
---

**Ce qui est attendu :**

- un namespace **`paiement`** qui impose le niveau `restricted` ;
- un compte de service **`paiement`**, sans jeton monté ;
- un Deployment **`paiement`** (Mémo `memo:2.0.0`) qui l'utilise, avec un système de fichiers **en lecture seule**, sans élévation de privilèges ni capacités ;
- un Service **`paiement`** (port 80 vers 8080).
