---
title: Activer le mode standalone de Next.js
points: 10
checks:
  - name: "next.config.mjs active output: \"standalone\""
    run: |-
      grep -Eq "output:[[:space:]]*['\"]standalone['\"]" nextjs/next.config.mjs
    expect:
      exit_code: 0
hints:
  - "Le fichier à modifier est `nextjs/next.config.mjs`, dans ton dossier de travail."
  - "Ajoute la clé `output` dans l'objet `nextConfig`."
---

Par défaut, `npm run build` produit un dossier `.next/` qui a besoin de **tous** les `node_modules` pour démarrer. En mode **standalone**, Next.js génère dans `.next/standalone/` un `server.js` autonome et ne garde que les dépendances **réellement utilisées**. C'est ce qui permet une image finale minuscule.

Modifie `~/nourri/nextjs/next.config.mjs` :

```js
/** @type {import('next').NextConfig} */
const nextConfig = {
  // Génère .next/standalone : un server.js autonome + uniquement
  // les node_modules réellement utilisés.
  output: "standalone",
};

export default nextConfig;
```
