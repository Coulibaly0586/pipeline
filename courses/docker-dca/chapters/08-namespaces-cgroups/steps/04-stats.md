---
title: Vérifier la limite en direct
points: 15
checks:
  - name: "docker stats affiche la limite de 512 Mo"
    run: |-
      docker stats --no-stream --format '{{.MemUsage}}' pg-limits
    expect:
      contains: "512MiB"
hints:
  - "--no-stream affiche une seule mesure au lieu de rafraîchir en continu."
---

```bash
docker stats --no-stream pg-limits      # colonne MEM USAGE / LIMIT = … / 512MiB
```

Une limite se change aussi à chaud, sans recréer le conteneur :

```bash
docker update --memory 256m --memory-swap 256m pg-limits
docker update --memory 512m --memory-swap 512m pg-limits   # on remet la valeur du chapitre
```

Une fois l'étape validée : `docker rm -f pg-limits`.
