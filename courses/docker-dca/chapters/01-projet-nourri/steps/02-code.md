---
title: Récupérer le code de départ
points: 40
checks:
  - name: "Le frontend Next.js est dans ~/nourri/nextjs"
    run: |-
      test -f nextjs/package.json && test -f nextjs/package-lock.json
  - name: "Le backend Strapi est dans ~/nourri/strapi"
    run: |-
      test -f strapi/package.json && test -f strapi/config/database.js
hints:
  - "Le dossier de travail de tout le cours est ~/nourri : les vérifications s'exécutent depuis là."
---

Le code de départ est sur le dépôt de la plateforme. Récupère **seulement** ce dossier, sans télécharger tout le dépôt :

```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/Coulibaly0586/pipeline.git /tmp/pipeline
git -C /tmp/pipeline sparse-checkout set projets/nourri-depart
cp -r /tmp/pipeline/projets/nourri-depart ~/nourri && rm -rf /tmp/pipeline
cd ~/nourri && ls
```

Tu dois voir `nextjs/` et `strapi/`, et **aucun** fichier Docker : c'est toi qui les écriras, chapitre après chapitre.
