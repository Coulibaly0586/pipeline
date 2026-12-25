---
title: Lancer Postgres avec des limites de production
points: 25
checks:
  - name: "pg-limits tourne"
    run: |-
      docker inspect -f '{{.State.Running}}' pg-limits
    expect:
      equals: "true"
  - name: "La mémoire est limitée à 512 Mo"
    run: |-
      docker inspect -f '{{.HostConfig.Memory}}' pg-limits
    expect:
      equals: "536870912"
  - name: "Le CPU est limité à 1 cœur"
    run: |-
      docker inspect -f '{{.HostConfig.NanoCpus}}' pg-limits
    expect:
      equals: "1000000000"
hints:
  - "512m = 512 × 1024 × 1024 = 536870912 octets. --cpus 1 = 1 000 000 000 nanocœurs."
---

```bash
docker run -d --name pg-limits --memory 512m --cpus 1 \
  -e POSTGRES_PASSWORD=test postgres:16-alpine

docker inspect pg-limits --format 'Mem={{.HostConfig.Memory}} CPU={{.HostConfig.NanoCpus}}'
```

Dans le Compose final de Nourri, ces limites protégeront les services les uns des autres :

```yaml
  postgres:
    deploy:
      resources:
        limits: { memory: 512M }
```
