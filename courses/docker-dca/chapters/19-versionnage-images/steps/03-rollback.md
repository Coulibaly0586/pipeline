---
title: Publier une nouvelle version, puis revenir en arrière
points: 25
checks:
  - name: "La version 1.1.0 est dans le registre"
    run: |-
      docker exec registry ls /var/lib/registry/docker/registry/v2/repositories/nourri-nextjs/_manifests/tags
    expect:
      contains: "1.1.0"
  - name: "1.1.0 est bien une image différente de 1.0.0"
    run: |-
      [ "$(docker image inspect -f '{{.Id}}' localhost:5000/nourri-nextjs:1.0.0)" != "$(docker image inspect -f '{{.Id}}' localhost:5000/nourri-nextjs:1.1.0)" ]
hints:
  - "Si 1.1.0 a le même ID que 1.0.0, la modification de page.js n'a pas été prise en compte : vérifie le fichier avant de reconstruire."
---

Modifie le titre dans `~/nourri/nextjs/app/page.js` (par exemple « Nourri v1.1 »), puis :

```bash
REG=localhost:5000
cd ~/nourri/nextjs
docker build -t $REG/nourri-nextjs:1.1.0 . && docker push $REG/nourri-nextjs:1.1.0

docker run -d --name front -p 3000:3000 $REG/nourri-nextjs:1.1.0     # la nouvelle version
docker rm -f front
docker run -d --name front -p 3000:3000 $REG/nourri-nextjs:1.0.0     # rollback instantané ✅
docker rm -f front
```

Le retour arrière prend quelques secondes **parce que** l'ancienne version a un tag précis. Avec `latest` seul, elle aurait été écrasée.

Dans le Compose final, les images seront nommées `${REGISTRY}/nourri-nextjs:${NEXTJS_TAG}`, avec les valeurs dans le `.env`.
