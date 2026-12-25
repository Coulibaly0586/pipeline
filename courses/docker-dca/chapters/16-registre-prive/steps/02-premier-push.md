---
title: Taguer et pousser la première image
points: 35
checks:
  - name: "L'image locale porte l'adresse du registre"
    run: |-
      docker image inspect localhost:5000/nourri-nextjs:1.0.0
  - name: "Le dépôt nourri-nextjs existe dans le registre"
    run: |-
      docker exec registry ls /var/lib/registry/docker/registry/v2/repositories
    expect:
      contains: "nourri-nextjs"
  - name: "Le tag 1.0.0 y est enregistré"
    run: |-
      docker exec registry ls /var/lib/registry/docker/registry/v2/repositories/nourri-nextjs/_manifests/tags
    expect:
      contains: "1.0.0"
hints:
  - "nourri-nextjs:1.0.0 vient du chapitre 13. Si elle n'existe plus, reconstruis-la avant de la taguer."
  - "Ces vérifications lisent directement le stockage du registre : elles marchent avant et après l'authentification."
---

```bash
docker tag nourri-nextjs:1.0.0 localhost:5000/nourri-nextjs:1.0.0
docker push localhost:5000/nourri-nextjs:1.0.0

curl http://localhost:5000/v2/_catalog                   # {"repositories":["nourri-nextjs"]}
curl http://localhost:5000/v2/nourri-nextjs/tags/list    # {"name":"nourri-nextjs","tags":["1.0.0"]}
```

Compare les deux images locales : `docker images | grep nourri-nextjs`. Elles ont le **même IMAGE ID** : `docker tag` n'a rien copié, il a ajouté une étiquette.
