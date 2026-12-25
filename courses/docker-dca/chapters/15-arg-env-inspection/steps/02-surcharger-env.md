---
title: Lire et surcharger un ENV à l'exécution
points: 15
checks:
  - name: "L'image a NODE_ENV=production par défaut"
    run: |-
      docker run --rm --entrypoint sh nourri-nextjs:1.0.0 -c 'echo $NODE_ENV'
    expect:
      equals: "production"
  - name: "-e PORT=4000 surcharge le PORT de l'image"
    run: |-
      docker run --rm -e PORT=4000 --entrypoint sh nourri-nextjs:1.0.0 -c 'echo $PORT'
    expect:
      equals: "4000"
hints:
  - "`--entrypoint sh` remplace `node` le temps d'une commande, pour pouvoir lancer `echo`."
---

Un `ENV`, lui, est présent **dans le conteneur**, et on peut le surcharger au lancement :

```bash
docker run --rm --entrypoint sh nourri-nextjs:1.0.0 -c 'echo PORT=$PORT NODE_ENV=$NODE_ENV'
docker run --rm -e PORT=4000 --entrypoint sh nourri-nextjs:1.0.0 -c 'echo PORT=$PORT'
```

Note les guillemets simples autour de `'echo $PORT'` : la variable est lue **dans le conteneur**, pas par le shell de ta VM.
