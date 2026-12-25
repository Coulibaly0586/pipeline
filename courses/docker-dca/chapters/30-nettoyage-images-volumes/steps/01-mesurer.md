---
title: Mesurer avant de supprimer
points: 15
checks:
  - name: "docker system df détaille images, conteneurs, volumes et cache"
    run: |-
      docker system df --format '{{.Type}}' | tr '\n' ' '
    expect:
      contains: "Build Cache"
hints:
  - "La colonne RECLAIMABLE indique ce qu'un nettoyage libérerait vraiment."
---

```bash
docker system df          # TYPE / TOTAL / ACTIVE / SIZE / RECLAIMABLE
docker system df -v       # le détail, élément par élément
docker images -f dangling=true
docker volume ls -f dangling=true
docker ps -a -f status=exited
```

Note la colonne **RECLAIMABLE** : après tous les builds du cours, c'est souvent plusieurs Go.
