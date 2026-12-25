---
title: Inventorier les drivers de volumes
points: 30
checks:
  - name: "Le driver de volume local est disponible"
    run: |-
      docker info --format '{{json .Plugins.Volume}}'
    expect:
      contains: "local"
hints:
  - "La liste des plugins est souvent vide sur une machine neuve : seul le driver local est intégré."
---

```bash
docker plugin ls                                    # plugins installés (souvent vide)
docker info --format '{{json .Plugins.Volume}}'     # ["local"]
```

Un seul driver intégré… mais il sait déjà monter du NFS, du tmpfs ou un périphérique bloc grâce à ses **options**.
