---
title: Observer les modes host et none
points: 25
checks:
  - name: "Avec --network none, le conteneur n'a que l'interface lo"
    run: |-
      docker run --rm --network none alpine:3.22 ip -o link | wc -l
    expect:
      equals: "1"
  - name: "Avec --network host, le conteneur voit les interfaces de l'hôte (docker0)"
    run: |-
      docker run --rm --network host alpine:3.22 ip -o link show docker0
    expect:
      exit_code: 0
hints:
  - "docker0 est le bridge par défaut, créé sur l'hôte : seul un conteneur en mode host le voit."
---

```bash
# HOST : le conteneur voit les interfaces de l'hôte
docker run --rm --network host alpine:3.22 ip a      # eth0, docker0… comme sur l'hôte
docker run --rm alpine:3.22 ip a                     # seulement lo + un eth0 virtuel

# NONE : aucune connectivité
docker run --rm --network none alpine:3.22 ip a              # seulement lo
docker run --rm --network none alpine:3.22 ping -c 1 1.1.1.1 # Network unreachable
```
