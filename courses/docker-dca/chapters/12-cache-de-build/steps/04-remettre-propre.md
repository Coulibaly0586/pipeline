---
title: Remettre le code propre
points: 15
checks:
  - name: "app/page.js ne contient plus de ligne « // modif »"
    run: |-
      grep -c '// modif' nextjs/app/page.js
    expect:
      equals: "0"
hints:
  - "Supprime les lignes ajoutées avec un éditeur, ou avec `sed -i '/\\/\\/ modif/d' app/page.js`."
  - "Si tu as modifié une version dans `package.json`, remets la valeur d'origine pour qu'elle corresponde au `package-lock.json`."
---

Les modifications faites pour les expériences ne doivent pas rester dans le projet :

```bash
cd ~/nourri/nextjs
sed -i '/\/\/ modif/d' app/page.js
git diff app/page.js package.json 2>/dev/null   # si ton dossier est suivi par git
```

Remets aussi la version d'origine dans `package.json` si tu l'as changée : sinon `npm ci` échouera au prochain build (le lock ne correspond plus).
