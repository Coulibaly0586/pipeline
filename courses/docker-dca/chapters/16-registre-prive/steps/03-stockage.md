---
title: Voir où le registre range les images
points: 20
checks:
  - name: "Le registre stocke des blobs (les layers) dans son volume"
    run: |-
      docker exec registry sh -c 'ls /var/lib/registry/docker/registry/v2/blobs/sha256 | wc -l'
    expect:
      gt: 0
hints:
  - "Les layers sont rangés par empreinte sha256, comme dans le stockage local de Docker."
---

Le registre n'est qu'un serveur de fichiers organisé :

```bash
docker exec registry find /var/lib/registry/docker/registry/v2 -maxdepth 3 -type d
docker volume inspect registry_data --format '{{.Mountpoint}}'
```

- `repositories/` : les dépôts, leurs tags et leurs manifestes ;
- `blobs/sha256/` : les layers et configurations, rangés par empreinte, **partagés** entre les images.

> Depuis une autre machine, en HTTP, il faudrait ajouter `"insecure-registries": ["IP_VM:5000"]` dans son daemon.json. On fera mieux au chapitre 21.

✔️ Le registre fonctionne… mais il est **ouvert à tous**. Chapitre suivant : l'authentification.
