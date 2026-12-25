---
title: Écrire un premier Dockerfile (volontairement naïf)
points: 20
checks:
  - name: "Le fichier nextjs/Dockerfile.naive existe"
    run: |-
      test -f nextjs/Dockerfile.naive
  - name: "La première instruction est FROM"
    run: |-
      grep -vE '^[[:space:]]*(#|$)' nextjs/Dockerfile.naive | head -n 1
    expect:
      matches: "^FROM\\s"
  - name: "Le CMD utilise la forme exec [\"...\"]"
    run: |-
      grep -Eq '^CMD[[:space:]]*\[' nextjs/Dockerfile.naive
hints:
  - "Le fichier se crée dans `~/nourri/nextjs/`, à côté de `package.json`."
  - "Forme exec = un tableau JSON : `CMD [\"npm\", \"start\"]`, avec des guillemets doubles."
---

On commence **simple et pas optimisé** : on l'améliorera aux chapitres 12 et 13. L'idée est d'avoir un point de départ à mesurer.

Dans `~/nourri/nextjs/`, crée **`Dockerfile.naive`** :

```dockerfile
# Image de base : Node 22 complète (Debian)
FROM node:22

# Dossier de travail dans l'image
WORKDIR /app

# Copier TOUT le code source
COPY . .

# Installer les dépendances puis compiler Next.js (au build)
RUN npm install
RUN npm run build

# Documenter le port
EXPOSE 3000

# Commande lancée à chaque démarrage du conteneur
CMD ["npm", "start"]
```

Relis chaque ligne avec le tableau de la théorie : `RUN` travaille **au build**, `CMD` **au démarrage**.
