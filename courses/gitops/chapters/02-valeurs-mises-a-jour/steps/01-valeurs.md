---
title: Des valeurs pour la staging et la production
points: 30
checks:
  - name: "En staging : 1 réplica, sur le NodePort 30081"
    run: |-
      helm template memo charts/memo -f charts/memo/values-staging.yaml | grep -E "^  replicas:|nodePort:" | tr -s ' ' | tr '\n' ' '
    expect:
      matches: "^(?=.*replicas: 1\\b)(?=.*nodePort: 30081\\b)"
  - name: "En production : 2 réplicas, sur le NodePort 30082, avec plus de mémoire"
    run: |-
      helm template memo charts/memo -f charts/memo/values-prod.yaml | grep -E "^  replicas:|nodePort:|memory: 128Mi" | tr -s ' ' | tr '\n' ' '
    expect:
      matches: "^(?=.*replicas: 2\\b)(?=.*memory: 128Mi\\b)(?=.*nodePort: 30082\\b)"
hints:
  - "Ne mets dans chaque fichier que ce qui diffère de values.yaml."
---

`charts/memo/values-staging.yaml` :

```yaml
service:
  nodePort: 30081
```

`charts/memo/values-prod.yaml` : deux réplicas, et plus de mémoire.

```yaml
replicaCount: 2

service:
  nodePort: 30082

resources:
  requests:
    cpu: 100m
    memory: 64Mi
  limits:
    memory: 128Mi
```

Compare ce que le chart génère pour chaque environnement :

```bash
diff <(helm template memo charts/memo -f charts/memo/values-staging.yaml) \
     <(helm template memo charts/memo -f charts/memo/values-prod.yaml)
```
