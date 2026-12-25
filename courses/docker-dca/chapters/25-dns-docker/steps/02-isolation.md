---
title: Prouver que le DNS respecte l'isolation des réseaux
points: 30
checks:
  - name: "Depuis nourri_web, strapi se résout (il est aussi sur web)"
    run: |-
      docker run --rm --network nourri_web alpine:3.22 nslookup strapi
    expect:
      exit_code: 0
  - name: "Depuis nourri_web, postgres est introuvable (il n'est que sur internal) 🔒"
    run: |-
      ! docker run --rm --network nourri_web alpine:3.22 nslookup postgres > /dev/null 2>&1
  - name: "postgres tourne bien (le test est honnête)"
    run: |-
      docker inspect -f '{{.State.Running}}' postgres
    expect:
      equals: "true"
hints:
  - "La 3e vérification empêche de « réussir » la 2e simplement parce que postgres serait arrêté."
---

Un conteneur placé seulement sur `nourri_web` joue le rôle de Traefik :

```bash
docker run -d --name traefik-test --network nourri_web alpine:3.22 sleep 300
docker exec traefik-test nslookup strapi        # ✅ strapi est aussi sur web
docker exec traefik-test nslookup postgres      # ❌ NXDOMAIN : postgres n'est que sur internal
docker rm -f traefik-test
```

Même si Traefik était compromis, l'attaquant ne pourrait même pas **trouver** la base de données.
