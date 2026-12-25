---
title: Observer le conteneur depuis l'hôte
points: 20
checks:
  - name: "Le processus du conteneur est un « postgres » visible depuis l'hôte"
    run: |-
      ps -o comm= -p "$(docker inspect -f '{{.State.Pid}}' pg-limits)"
    expect:
      equals: "postgres"
hints:
  - "docker inspect -f '{{.State.Pid}}' donne le PID tel que l'HÔTE le voit, pas celui de l'intérieur."
---

```bash
PID=$(docker inspect -f '{{.State.Pid}}' pg-limits)
ps -fp $PID                         # un processus « postgres » ordinaire sur l'hôte !
sudo ls -l /proc/$PID/ns/           # ses namespaces : pid, net, mnt, uts, ipc…
sudo lsns -p $PID
```

Pour entrer dans **un seul** de ses namespaces, par exemple le réseau :

```bash
sudo nsenter -t $PID -n ip a        # la vue réseau du conteneur, avec les outils de l'hôte
```
