---
title: Constater le problème avec le Dockerfile naïf
points: 10
checks:
  - name: "L'image nourri-nextjs:naive existe"
    run: |-
      docker image inspect nourri-nextjs:naive
hints:
  - "`time` devant une commande affiche sa durée (ligne `real`)."
---

Construis l'image naïve, modifie une ligne de code, puis reconstruis en mesurant le temps :

```bash
cd ~/nourri/nextjs
time docker build -f Dockerfile.naive -t nourri-nextjs:naive .      # 1er build
echo "// modif" >> app/page.js
time docker build -f Dockerfile.naive -t nourri-nextjs:naive .      # npm install REFAIT 😩
```

Regarde la sortie du 2e build : `COPY . .` est invalidé par ta modification, donc `RUN npm install` repart de zéro alors que **les dépendances n'ont pas changé**. Note le temps.
