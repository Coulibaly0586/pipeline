---
title: Suivre le cycle de vie d'un conteneur avec docker events
points: 30
checks:
  - name: "Le daemon a enregistré l'arrêt de pg-watch (die)"
    run: |-
      docker events --since 2h --until "$(date +%s)" --filter container=pg-watch --format '{{.Action}}'
    expect:
      contains: "die"
  - name: "… et sa suppression (destroy)"
    run: |-
      docker events --since 2h --until "$(date +%s)" --filter container=pg-watch --format '{{.Action}}'
    expect:
      contains: "destroy"
hints:
  - "--until rend la main au lieu d'attendre de nouveaux événements : pratique dans un script."
  - "Le daemon ne garde en mémoire que les 256 derniers événements : si tu as beaucoup utilisé Docker depuis, refais la manipulation puis valide tout de suite."
---

Ouvre **deux terminaux**. Dans le premier :

```bash
docker events
```

Dans le second :

```bash
docker run -d --name pg-watch -e POSTGRES_PASSWORD=test postgres:16-alpine
docker stop pg-watch && docker rm pg-watch
```

Dans le premier terminal défilent `create`, `start`, `kill`, `die`, `stop`, `destroy` : tout le cycle de vie d'un conteneur. Filtre pour ne garder que les morts de conteneurs :

```bash
docker events --filter type=container --filter event=die
```
