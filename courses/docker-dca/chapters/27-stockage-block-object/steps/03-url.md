---
title: Lire un objet par son URL
points: 20
checks:
  - name: "L'objet est lisible par une simple requête HTTP"
    run: |-
      curl -s http://localhost:8333/uploads/bonjour.txt
    expect:
      exit_code: 0
      equals: "Bonjour Nourri"
hints:
  - "L'URL suit la forme http://serveur/<bucket>/<objet> : pas de chemin de disque, pas de montage."
---

Un objet n'a pas de chemin sur un disque : il a une **URL**.

```bash
curl http://localhost:8333/uploads/bonjour.txt      # Bonjour Nourri
```

N'importe quelle machine du réseau peut lire ce fichier de la même façon : c'est ce qui permet à plusieurs serveurs Strapi de partager les photos des recettes.

> ⚠️ Ce serveur de formation est **ouvert à tous** (aucune vérification des identifiants). En production, un stockage objet exige des clés d'accès et des droits par bucket.

Une fois l'étape validée :

```bash
docker rm -fv s3
```

Le `-v` n'est pas un détail : l'image déclare `VOLUME /data`, donc le conteneur a créé un **volume anonyme**. Sans `-v`, il resterait orphelin sur le disque. On revient sur ce piège au chapitre 28.
