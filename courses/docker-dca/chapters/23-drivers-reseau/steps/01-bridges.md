---
title: Bridge personnalisé contre bridge par défaut
points: 30
checks:
  - name: "Sur nourri_internal, pg-bridge se trouve par son nom"
    run: |-
      docker run --rm --network nourri_internal alpine:3.22 nslookup pg-bridge
    expect:
      exit_code: 0
  - name: "Sur le bridge par défaut, pg-default est introuvable par son nom"
    run: |-
      ! docker run --rm alpine:3.22 nslookup pg-default > /dev/null 2>&1
  - name: "pg-default tourne bien sur le bridge par défaut (le test est honnête)"
    run: |-
      docker inspect -f '{{range $k, $v := .NetworkSettings.Networks}}{{$k}}{{end}} {{.State.Running}}' pg-default
    expect:
      equals: "bridge true"
hints:
  - "La 3e vérification empêche de « réussir » la 2e en oubliant simplement de lancer pg-default."
---

```bash
# BRIDGE personnalisé : DNS par nom ✅
docker run -d --name pg-bridge --network nourri_internal -e POSTGRES_PASSWORD=test postgres:16-alpine
docker run --rm --network nourri_internal alpine:3.22 ping -c 2 pg-bridge

# BRIDGE par défaut : pas de DNS ❌
docker run -d --name pg-default -e POSTGRES_PASSWORD=test postgres:16-alpine
docker run --rm alpine:3.22 ping -c 2 pg-default          # bad address 'pg-default'
```

Même image, même commande, seul le réseau change. C'est pour ça qu'on ne laisse jamais une stack sur le bridge par défaut.
