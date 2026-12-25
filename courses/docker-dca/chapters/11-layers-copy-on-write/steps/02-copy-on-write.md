---
title: Observer le copy-on-write en action
points: 30
checks:
  - name: "docker diff montre /app/package.json modifié (C)"
    run: |-
      docker diff cow
    expect:
      contains: "C /app/package.json"
  - name: "docker diff montre /tmp/nouveau ajouté (A)"
    run: |-
      docker diff cow
    expect:
      contains: "A /tmp/nouveau"
  - name: "L'image d'origine n'a pas été modifiée"
    run: |-
      docker run --rm nourri-nextjs:naive tail -n 1 /app/package.json
    expect:
      exit_code: 0
      not_contains: "modifié"
hints:
  - "Le conteneur doit s'appeler exactement `cow` et rester présent jusqu'à la validation."
  - "`docker diff` liste la couche en écriture : A = ajouté, C = changé, D = supprimé."
---

Lance un conteneur, puis modifie un fichier **de l'image** et crée un nouveau fichier :

```bash
docker run -d --name cow nourri-nextjs:naive
docker exec cow sh -c 'echo "modifié" >> /app/package.json && touch /tmp/nouveau'
```

Regarde ce que contient la **couche en écriture** du conteneur :

```bash
docker diff cow              # C /app/package.json   A /tmp/nouveau …
docker ps -s --filter name=cow   # SIZE = la couche en écriture, toute petite
```

Le fichier modifié a été **copié** dans la couche du conteneur. L'image, elle, est intacte, et un nouveau conteneur repart de zéro :

```bash
docker run --rm nourri-nextjs:naive tail -1 /app/package.json   # pas de "modifié"
```

Une fois l'étape validée : `docker rm -f cow`. La modification disparaît avec le conteneur.
