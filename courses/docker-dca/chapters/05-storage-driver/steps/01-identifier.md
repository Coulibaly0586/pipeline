---
title: Identifier le driver et le dossier de données
points: 20
checks:
  - name: "Le storage driver est overlay2 (ou overlayfs avec containerd)"
    run: |-
      docker info --format '{{.Driver}}'
    expect:
      matches: "^(overlay2|overlayfs)$"
  - name: "Le dossier de données de Docker est connu"
    run: |-
      docker info --format '{{.DockerRootDir}}'
    expect:
      matches: "^/"
hints:
  - "Si le driver n'est pas overlay2, vérifie la clé storage-driver de /etc/docker/daemon.json (chapitre 04)."
---

```bash
docker info --format 'Driver={{.Driver}}  Root={{.DockerRootDir}}'
docker info | grep -A3 "Storage Driver"
```

Tu dois lire `overlay2`. Si tu vois `overlayfs` avec la mention `driver-type: io.containerd.snapshotter.v1`, ton Docker utilise le **containerd image store** : c'est le nouveau défaut, le principe d'empilement reste le même.
