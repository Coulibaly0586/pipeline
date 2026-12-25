---
title: Observer la sandbox et l'endpoint d'un conteneur
points: 30
checks:
  - name: "pg-net est connecté à nourri_internal"
    run: |-
      docker inspect -f '{{range $k, $v := .NetworkSettings.Networks}}{{$k}} {{end}}' pg-net
    expect:
      contains: "nourri_internal"
  - name: "pg-net a sa propre sandbox (namespace réseau)"
    run: |-
      docker inspect -f '{{.NetworkSettings.SandboxKey}}' pg-net
    expect:
      contains: "/netns/"
hints:
  - "La sandbox est un namespace net, comme vu au chapitre 08 : SandboxKey en donne le chemin côté hôte."
---

```bash
docker run -d --name pg-net --network nourri_internal -e POSTGRES_PASSWORD=test postgres:16-alpine

docker network inspect nourri_internal --format '{{json .Containers}}' | python3 -m json.tool   # l'endpoint
docker inspect pg-net --format '{{.NetworkSettings.SandboxKey}}'      # /var/run/docker/netns/xxxx
ip link | grep veth                                                    # l'autre bout, côté hôte
```

Chaque endpoint est une paire **veth** : un bout dans la sandbox du conteneur (son `eth0`), l'autre branché sur le bridge du réseau, côté hôte.
