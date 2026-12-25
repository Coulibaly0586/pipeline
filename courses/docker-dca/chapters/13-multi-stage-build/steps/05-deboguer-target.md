---
title: Déboguer une étape intermédiaire avec --target
points: 10
checks:
  - name: "L'image nourri-nextjs:builder existe"
    run: |-
      docker image inspect nourri-nextjs:builder
    expect:
      exit_code: 0
  - name: "L'étape builder contient bien .next/standalone/server.js"
    run: |-
      docker run --rm nourri-nextjs:builder ls .next/standalone
    expect:
      contains: "server.js"
hints:
  - "`--target` prend le **nom** d'une étape, celui écrit après `AS`."
---

Quand l'image finale ne marche pas, il faut pouvoir **regarder dans les étapes intermédiaires**. `--target` arrête le build à l'étape demandée :

```bash
docker build --target builder -t nourri-nextjs:builder .
docker run --rm nourri-nextjs:builder ls .next/standalone
```

Tu dois voir `server.js` : c'est exactement ce que l'étape `runner` récupère.

✔️ **Bilan** : même site, image **~6 fois plus légère**, qui tourne en non-root.
