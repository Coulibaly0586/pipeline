---
title: "Panne 2 : le port est déjà pris"
points: 20
checks:
  - name: "Un seul conteneur publie le port 3000"
    run: |-
      docker ps --filter publish=3000 -q | wc -l
    expect:
      equals: "1"
  - name: "Le conteneur de test nextjs2 a été supprimé"
    run: |-
      docker ps -a --filter name=^nextjs2$ -q | wc -l
    expect:
      equals: "0"
hints:
  - "docker ps --filter publish=3000 répond à la question « qui a pris ce port ? »."
---

```bash
docker run -d --name nextjs2 -p 3000:3000 nourri-nextjs:1.0.0
#   Bind for 0.0.0.0:3000 failed: port is already allocated
```

Qui a pris le port ?

```bash
docker ps --filter publish=3000                 # côté Docker
sudo ss -tlnp | grep :3000                      # côté système (docker-proxy)
journalctl -u docker --since "5 min ago" | grep -iE "allocated|failed" | tail -3
```

Le conteneur `nextjs2` a été **créé** mais pas démarré : il traîne dans `docker ps -a`. Supprime-le :

```bash
docker rm -f nextjs2
```
