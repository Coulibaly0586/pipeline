---
title: Repérer le stockage bloc de la VM
points: 20
checks:
  - name: "Les données de Docker sont sur un périphérique bloc"
    run: |-
      df --output=source "$(docker info --format '{{.DockerRootDir}}')" 2>/dev/null | tail -n 1
    expect:
      matches: "^/dev/"
hints:
  - "La source affichée est un disque (/dev/sda1, /dev/vda1, /dev/mapper/… avec LVM) : c'est du stockage bloc."
---

```bash
lsblk                                            # les disques blocs de la VM
docker info --format '{{.DockerRootDir}}'        # où Docker range ses données
df -h "$(docker info --format '{{.DockerRootDir}}')"   # sur quel disque
docker volume ls
```

Tous les volumes locaux, donc la future base de Nourri, vivent sur ce disque. S'il est lent ou plein, la base l'est aussi.
