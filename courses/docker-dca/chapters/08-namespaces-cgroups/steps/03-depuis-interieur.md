---
title: La vue de l'intérieur, et la preuve que ce n'est pas une VM
points: 20
checks:
  - name: "Dans le conteneur, postgres est le PID 1"
    run: |-
      docker exec pg-limits cat /proc/1/comm
    expect:
      equals: "postgres"
  - name: "Le conteneur utilise le même noyau que l'hôte"
    run: |-
      [ "$(uname -r)" = "$(docker exec pg-limits uname -r)" ]
hints:
  - "Le namespace pid donne au conteneur sa propre numérotation : le même processus a un PID différent sur l'hôte."
---

Compare avec ce que voit le conteneur :

```bash
docker exec pg-limits ps aux               # postgres est PID 1, presque rien d'autre
docker exec pg-limits hostname             # l'ID court du conteneur (namespace uts)
docker exec pg-limits cat /etc/os-release  # Alpine… alors que l'hôte est Debian (namespace mnt)
uname -r; docker exec pg-limits uname -r   # le MÊME noyau !
```

Cette dernière expérience est **la preuve** qu'un conteneur n'est pas une VM : il n'y a pas de namespace pour le noyau.
