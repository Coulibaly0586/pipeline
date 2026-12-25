---
title: Lire les logs comme un pro
points: 20
checks:
  - name: "Les logs de pg-logs montrent que Postgres est prêt"
    run: |-
      docker logs pg-logs 2>&1
    expect:
      contains: "ready to accept connections"
hints:
  - "Postgres écrit sur stderr : sans 2>&1, une partie des lignes ne passe pas dans le pipe."
---

```bash
docker logs pg-logs | tail -5                  # dernières lignes
docker logs -f --tail 20 pg-logs               # suivre en direct (Ctrl+C pour quitter)
docker logs --since 10m -t pg-logs             # 10 dernières minutes, horodatées
```

Cherche la ligne `database system is ready to accept connections` : c'est le signal que Postgres est prêt. On s'en servira au chapitre 34 pour les healthchecks.
