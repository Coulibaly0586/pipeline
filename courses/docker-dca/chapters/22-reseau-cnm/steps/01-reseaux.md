---
title: Créer les réseaux de Nourri
points: 30
checks:
  - name: "nourri_web existe (driver bridge)"
    run: |-
      docker network inspect -f '{{.Driver}}' nourri_web
    expect:
      equals: "bridge"
  - name: "nourri_internal existe et est interne (sans accès à Internet)"
    run: |-
      docker network inspect -f '{{.Internal}}' nourri_internal
    expect:
      equals: "true"
hints:
  - "--internal se donne à la création : on ne peut pas le changer après coup, il faut recréer le réseau."
---

```bash
docker network create nourri_web
docker network create --internal nourri_internal     # --internal : pas de sortie vers l'extérieur
docker network ls | grep nourri
docker network inspect nourri_internal --format '{{.Driver}} {{.Internal}} {{json .IPAM.Config}}'
```

Dans `IPAM.Config`, tu vois le sous-réseau attribué automatiquement par le driver IPAM (par exemple `172.19.0.0/16`).

👉 Garde `nourri_web` et `nourri_internal` : on s'en sert jusqu'au chapitre 26.
