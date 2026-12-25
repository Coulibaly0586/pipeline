---
title: Deux conteneurs, avec et sans politique de redémarrage
points: 25
checks:
  - name: "pg-test a la politique unless-stopped"
    run: |-
      docker inspect -f '{{.HostConfig.RestartPolicy.Name}}' pg-test
    expect:
      equals: "unless-stopped"
  - name: "pg-sans-restart n'a aucune politique (no)"
    run: |-
      docker inspect -f '{{.HostConfig.RestartPolicy.Name}}' pg-sans-restart
    expect:
      equals: "no"
hints:
  - "Les noms doivent être exactement pg-test et pg-sans-restart."
---

Lance deux Postgres identiques, à une option près :

```bash
# AVEC politique de redémarrage
docker run -d --name pg-test --restart unless-stopped \
  -e POSTGRES_PASSWORD=test postgres:16-alpine

# SANS politique
docker run -d --name pg-sans-restart -e POSTGRES_PASSWORD=test postgres:16-alpine

docker ps
```

Les deux tournent. La différence ne se verra qu'au prochain redémarrage de la machine.
