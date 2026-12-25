---
title: Vérifier qu'aucun secret ne fuit, puis nettoyer
points: 15
checks:
  - name: "Aucun mot de passe ni secret dans l'historique des images"
    run: |-
      docker image inspect nourri-nextjs:1.0.0 nourri-strapi:1.0.0 > /dev/null &&
      for image in nourri-nextjs:1.0.0 nourri-strapi:1.0.0; do
        docker history --no-trunc --format '{{.CreatedBy}}' "$image"
      done | grep -Eic 'password|secret|app_keys=|jwt'
    expect:
      equals: "0"
  - name: "L'image de test nourri-nextjs:argtest a été supprimée"
    run: |-
      docker image inspect nourri-nextjs:argtest
    expect:
      exit_code: 1
hints:
  - "Si un secret apparaît, il vient d'un `ARG` ou d'un `ENV` du Dockerfile : retire-le et passe la valeur au `docker run`."
---

Un secret passé en `ARG` ou en `ENV` reste **lisible par quiconque récupère l'image**. Vérifie l'historique complet des deux images :

```bash
docker history --no-trunc nourri-nextjs:1.0.0
docker history --no-trunc nourri-strapi:1.0.0
```

Tu ne dois voir aucun mot de passe ni clé. Les secrets de Strapi sont passés au `docker run` (chapitre 14), jamais au build.

Supprime ensuite l'image de test :

```bash
docker rmi nourri-nextjs:argtest
```

✔️ **Fin du module Images** : tu as 2 images propres, `nourri-nextjs:1.0.0` et `nourri-strapi:1.0.0`.
