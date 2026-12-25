## Comment fonctionne le cache

Pour chaque instruction, Docker regarde s'il a **déjà un layer** produit par **la même instruction**, sur **le même layer parent** :

- pour `COPY` / `ADD` : il compare aussi le **contenu (checksum) des fichiers copiés** ;
- pour `RUN` : il compare seulement **le texte de la commande**, pas son résultat !

Si oui → `CACHED`, instantané. **Dès qu'un layer est invalidé, TOUS les layers suivants sont reconstruits.**

```
 COPY . .           ← tu modifies page.js → INVALIDÉ
 RUN npm install    ← reconstruit (2 min) alors que les dépendances n'ont pas changé ! 😩
 RUN npm run build  ← reconstruit
```

## La règle d'or

- **En haut** : ce qui change **rarement** (image de base, paquets système, dépendances).
- **En bas** : ce qui change **souvent** (le code source).

Pour Nourri : **copier `package.json` + `package-lock.json` AVANT le code source.**

## `npm install` vs `npm ci`

`npm ci` installe **exactement** les versions du `package-lock.json` : le build est **reproductible**. Il échoue si le lock et `package.json` ne correspondent pas, et c'est voulu.

## Autres bonnes pratiques

- Toujours `apt-get update && apt-get install` dans le **même** `RUN` (sinon l'index en cache est périmé).
- Nettoyer dans le même `RUN` : `RUN apt-get update && apt-get install -y x && rm -rf /var/lib/apt/lists/*`
- Un bon `.dockerignore` évite d'invalider `COPY . .` à cause de fichiers inutiles.

> ⚠️ Le cache **accélère** le build, il ne **réduit pas** la taille de l'image.
