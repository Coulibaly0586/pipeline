---
title: Configurer et publier
points: 35
checks:
  - name: "Les pods reçoivent MEMO_ENV=production"
    run: |-
      kubectl -n projet exec deploy/memo -- printenv MEMO_ENV
    expect:
      equals: "production"
  - name: "La valeur vient de la ConfigMap memo-config"
    run: |-
      kubectl -n projet get deployment memo -o jsonpath='{.spec.template.spec.containers[0].env[*].valueFrom.configMapKeyRef.name} {.spec.template.spec.containers[0].envFrom[*].configMapRef.name}'
    expect:
      contains: "memo-config"
  - name: "Le Service memo répartit le trafic sur les 3 pods"
    run: |-
      kubectl -n projet get endpointslices -l kubernetes.io/service-name=memo -o jsonpath='{range .items[*].endpoints[*]}{.addresses[0]}{"\n"}{end}' | grep -c .
    expect:
      equals: "3"
  - name: "Mémo répond sur http://projet.localhost:8088, par la Gateway"
    run: |-
      curl -s -H 'Host: projet.localhost' http://127.0.0.1:8088/sante
    expect:
      contains: '"statut": "ok"'
hints:
  - "La Gateway traefik-gateway (namespace traefik) accepte les HTTPRoute de tous les namespaces."
  - "Pour la ConfigMap : env avec valueFrom.configMapKeyRef, ou envFrom avec configMapRef (chapitre 4)."
  - "Le Service écoute sur le port 80 et vise le port 8080 des pods."
---

**Ce qui est attendu :**

- une ConfigMap `memo-config` qui fixe `MEMO_ENV` à `production`, transmise aux pods (pas de valeur écrite en dur dans le Deployment) ;
- un Service `memo` (port 80) devant les 3 pods ;
- une HTTPRoute qui publie Mémo sur l'hôte `projet.localhost`, par la Gateway du cours : `curl -H 'Host: projet.localhost' http://127.0.0.1:8088/sante` doit répondre.
