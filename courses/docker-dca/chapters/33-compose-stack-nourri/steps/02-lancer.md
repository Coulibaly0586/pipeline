---
title: Lancer la stack complète
points: 25
checks:
  - name: "Les 4 services tournent"
    run: |-
      docker compose ps --services --status running | wc -l
    expect:
      equals: "4"
  - name: "Seul traefik publie des ports"
    run: |-
      for c in $(docker compose ps -q postgres strapi nextjs); do docker port "$c"; done | wc -l
    expect:
      equals: "0"
hints:
  - "Strapi redémarre une ou deux fois au premier lancement ? C'est normal ici, et c'est tout le sujet du chapitre 34."
---

```bash
docker compose up -d --build
docker compose ps
docker compose logs -f strapi      # Ctrl+C sur « Strapi started successfully »
```

Au premier lancement, Strapi peut redémarrer une ou deux fois si Postgres n'est pas encore prêt : `depends_on` seul ne suffit pas. On règle ça au **chapitre suivant**.
