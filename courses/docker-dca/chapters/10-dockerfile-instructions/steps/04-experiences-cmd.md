---
title: Expérimenter CMD et inspecter l'image
points: 20
checks:
  - name: "Remplacer le CMD fonctionne : node -v affiche une v22"
    run: |-
      docker run --rm nourri-nextjs:naive node -v
    expect:
      matches: "^v22\\."
  - name: "Le CMD par défaut de l'image est [\"npm\",\"start\"]"
    run: |-
      docker image inspect nourri-nextjs:naive --format '{{json .Config.Cmd}}'
    expect:
      equals: '["npm","start"]'
  - name: "Le port 3000 est documenté par EXPOSE"
    run: |-
      docker image inspect nourri-nextjs:naive --format '{{json .Config.ExposedPorts}}'
    expect:
      contains: "3000/tcp"
hints:
  - "Tout ce que tu écris après le nom de l'image remplace le `CMD`."
---

Ce qu'on écrit après le nom de l'image **remplace le CMD** :

```bash
docker run --rm nourri-nextjs:naive node -v        # affiche la version de Node, pas le site
docker run --rm -it nourri-nextjs:naive bash       # explorer : ls /app → sources, node_modules, .next…
```

Regarde maintenant la **taille** de l'image : note-la, on y reviendra.

```bash
docker images nourri-nextjs                         # ~1,3 Go 👀
```

Une fois l'étape validée, supprime le conteneur :

```bash
docker rm -f nextjs-naive
```

✔️ **Bilan** : ta première image Nourri tourne. Elle est lourde : c'est le point de départ des chapitres suivants.
