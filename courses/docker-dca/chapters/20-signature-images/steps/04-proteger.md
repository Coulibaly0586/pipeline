---
title: Prouver que la signature protège la production
points: 15
checks:
  - name: "L'image non signée nourri-nextjs:1.1.0 est refusée"
    run: |-
      ! cosign verify --key ~/cosign/cosign.pub --allow-insecure-registry --insecure-ignore-tlog=true localhost:5000/nourri-nextjs:1.1.0 > /dev/null 2>&1
  - name: "La bonne image 1.0.0 est toujours vérifiée (remise en place après l'attaque)"
    run: |-
      cosign verify --key ~/cosign/cosign.pub --allow-insecure-registry --insecure-ignore-tlog=true localhost:5000/nourri-nextjs:1.0.0
    expect:
      exit_code: 0
hints:
  - "N'oublie pas de remettre la bonne image sous le tag 1.0.0 à la fin : la 2e vérification le contrôle."
---

Une image **non signée** :

```bash
REG=localhost:5000
cosign verify --key ~/cosign/cosign.pub --allow-insecure-registry --insecure-ignore-tlog=true $REG/nourri-nextjs:1.1.0
#   Error: no signatures found   ← la production doit refuser de la déployer
```

Maintenant, simule une attaque : quelqu'un remplace l'image derrière le tag `1.0.0`.

```bash
docker tag nourri-nextjs:naive $REG/nourri-nextjs:1.0.0 && docker push $REG/nourri-nextjs:1.0.0
cosign verify --key ~/cosign/cosign.pub --allow-insecure-registry --insecure-ignore-tlog=true $REG/nourri-nextjs:1.0.0
#   Error: no signatures found   ← détecté : le nouveau digest n'a pas de signature
```

Le tag est le même, mais le **digest** a changé : la signature ne le couvre pas. Remets la bonne image :

```bash
docker tag nourri-nextjs:1.0.0 $REG/nourri-nextjs:1.0.0 && docker push $REG/nourri-nextjs:1.0.0
```
