---
title: Activer Docker au démarrage
points: 25
checks:
  - name: "docker.service est activé au boot"
    run: |-
      systemctl is-enabled docker
    expect:
      equals: "enabled"
  - name: "docker.service tourne"
    run: |-
      systemctl is-active docker
    expect:
      equals: "active"
  - name: "containerd.service est activé au boot"
    run: |-
      systemctl is-enabled containerd
    expect:
      equals: "enabled"
hints:
  - "Une seule commande active et démarre les deux services : sudo systemctl enable --now docker containerd"
---

```bash
sudo systemctl enable --now docker containerd
systemctl is-enabled docker        # enabled
systemctl is-active docker         # active
systemctl status docker
```

Regarde comment le daemon est lancé :

```bash
systemctl cat docker               # ligne ExecStart=/usr/bin/dockerd -H fd:// …
```

Retiens ce `-H fd://` : il posera problème au chapitre 07, quand on ouvrira Docker au réseau.
