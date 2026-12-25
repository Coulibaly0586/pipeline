---
title: Faire le ménage côté local
points: 15
checks:
  - name: "Il ne reste aucune image orpheline (dangling) en local"
    run: |-
      docker images -f dangling=true -q | wc -l
    expect:
      equals: "0"
hints:
  - "docker image prune ne supprime que les images <none>:<none> : tes images taguées ne risquent rien."
---

```bash
docker images -f dangling=true     # les <none>:<none>
docker image prune                 # les supprimer
```

Chaque rebuild d'une image sous le même tag laisse l'ancienne version orpheline. Sur un serveur de CI qui construit plusieurs fois par jour, c'est le premier poste de saturation du disque.

✔️ **Bilan** : le registre ne contient plus que les versions utiles de `nourri-nextjs` et `nourri-strapi`.
