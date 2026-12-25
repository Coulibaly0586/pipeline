---
title: Envoyer les logs d'un seul conteneur vers journald
points: 30
checks:
  - name: "pg-journal utilise le driver journald"
    run: |-
      docker inspect pg-journal --format '{{.HostConfig.LogConfig.Type}}'
    expect:
      equals: "journald"
  - name: "docker logs fonctionne quand même (dual logging)"
    run: |-
      docker logs pg-journal 2>&1
    expect:
      contains: "ready to accept connections"
hints:
  - "L'option --log-driver se place AVANT le nom de l'image dans docker run."
---

La configuration par conteneur l'emporte sur la configuration globale :

```bash
docker run -d --name pg-journal --log-driver journald -e POSTGRES_PASSWORD=test postgres:16-alpine
journalctl CONTAINER_NAME=pg-journal --no-pager | tail -5
docker logs pg-journal | tail -2       # marche aussi, grâce au dual logging
```

Une fois l'étape validée, fais le ménage :

```bash
docker rm -f pg-logs pg-journal
```
