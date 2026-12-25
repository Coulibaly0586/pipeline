---
title: Vérifier qu'un réseau interne ne sort pas sur Internet
points: 25
checks:
  - name: "Depuis nourri_internal, Internet est inaccessible"
    run: |-
      ! docker run --rm --network nourri_internal alpine:3.22 ping -c 1 -W 3 1.1.1.1 > /dev/null 2>&1
  - name: "Depuis nourri_web, Internet est accessible"
    run: |-
      docker run --rm --network nourri_web alpine:3.22 ping -c 1 -W 3 1.1.1.1
    expect:
      exit_code: 0
hints:
  - "Si la 2e vérification échoue aussi, c'est la VM elle-même qui n'a pas Internet (ou le ping est bloqué par ton réseau)."
---

```bash
docker run --rm --network nourri_internal alpine:3.22 ping -c 1 1.1.1.1   # échoue
docker run --rm --network nourri_web alpine:3.22 ping -c 1 1.1.1.1        # OK
```

C'est exactement ce qu'on veut pour PostgreSQL : même compromise, la base ne peut pas exfiltrer de données vers Internet.

Une fois l'étape validée : `docker rm -f pg-bridge pg-default`.
