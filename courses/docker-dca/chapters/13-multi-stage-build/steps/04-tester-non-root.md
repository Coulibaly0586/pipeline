---
title: Lancer l'application et vérifier qu'elle tourne en non-root
points: 15
checks:
  - name: "Le processus node tourne avec l'UID 1001 (non-root)"
    run: |-
      docker run --rm nourri-nextjs:1.0.0 -e "console.log(process.getuid())"
    expect:
      equals: "1001"
  - name: "Le conteneur « nextjs » est démarré"
    run: |-
      docker inspect -f '{{.State.Running}}' nextjs
    expect:
      equals: "true"
  - name: "Le site répond sur http://localhost:3000"
    run: |-
      curl -s -o /dev/null -w '%{http_code}' http://localhost:3000
    expect:
      equals: "200"
hints:
  - "L'argument passé à `docker run` remplace `CMD`, mais `ENTRYPOINT [\"node\"]` reste : tu exécutes donc `node -e ...`."
  - "Garde le conteneur `nextjs` démarré jusqu'à la validation, puis supprime-le."
---

Vérifie d'abord **qui** exécute l'application. L'argument remplace `CMD`, mais `ENTRYPOINT node` reste en place :

```bash
docker run --rm nourri-nextjs:1.0.0 -e "console.log(process.getuid())"
# 1001 → non-root ✅
```

Si l'application est compromise, l'attaquant **n'est pas root** dans le conteneur.

Lance ensuite le site et teste-le :

```bash
docker run -d --name nextjs -p 3000:3000 nourri-nextjs:1.0.0
curl -s http://localhost:3000 | grep -o "Strapi injoignable"
```

> Le message « Strapi injoignable » est normal : Strapi n'est pas encore lancé. L'important est que Next.js réponde.

Une fois l'étape validée, fais le ménage :

```bash
docker rm -f nextjs
```
