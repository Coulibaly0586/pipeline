---
title: PostgreSQL sur le réseau interne, sans aucun port publié
points: 25
checks:
  - name: "postgres n'est connecté qu'à nourri_internal"
    run: |-
      docker inspect -f '{{range $k, $v := .NetworkSettings.Networks}}{{$k}} {{end}}' postgres
    expect:
      equals: "nourri_internal"
  - name: "postgres ne publie aucun port sur l'hôte"
    run: |-
      docker port postgres | wc -l
    expect:
      equals: "0"
hints:
  - "Sans -p, un conteneur n'est joignable que depuis les réseaux Docker auxquels il est connecté."
---

```bash
docker run -d --name postgres --network nourri_internal \
  -e POSTGRES_DB=nourri -e POSTGRES_USER=nourri -e POSTGRES_PASSWORD=nourri \
  postgres:16-alpine
docker port postgres        # (rien) : inaccessible depuis l'extérieur ✅
```

⚠️ **Laisse ce conteneur tourner** : les chapitres 25 et 26 l'utilisent.
