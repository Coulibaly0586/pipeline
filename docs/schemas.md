# Les schémas des cours (Excalidraw)

Les schémas des cours sont dessinés avec [Excalidraw](https://excalidraw.com) : trait à main levée, police manuscrite, une couleur par composant. En thème sombre, le site inverse leurs couleurs comme le fait Excalidraw.

| Fichier | Rôle |
|---|---|
| `courses/<cours>/schemas/<nom>.excalidraw` | **la source** : elle s'ouvre et se retouche sur excalidraw.com |
| `frontend/public/schemas/<cours>/<nom>.svg` | l'image affichée, **générée** à partir de la source |
| `frontend/scripts/schemas/exporter.mjs` | l'export SVG, avec la vraie bibliothèque d'Excalidraw |
| `frontend/scripts/schemas/dessin.mjs` | des briques pour écrire un schéma en code (boîtes, zones, flèches liées) |

## Retoucher un schéma

1. Sur https://excalidraw.com, menu ☰ → **Ouvrir**, et choisis le fichier `.excalidraw`.
2. Retouche-le, puis menu ☰ → **Enregistrer sous** (même nom, même dossier).
3. Régénère l'image (il faut un accès à Internet : la bibliothèque est chargée depuis esm.sh) :

   ```bash
   cd frontend
   node scripts/schemas/exporter.mjs <cours>/<nom>     # ou sans argument : tous les schémas
   ```

4. Commite la source **et** le SVG.

## Ajouter un schéma

Dessine-le sur excalidraw.com et enregistre-le dans `courses/<cours>/schemas/`, exporte-le comme ci-dessus, puis cite-le dans le Markdown du cours, **seul dans son paragraphe** :

```markdown
![Une phrase qui résume le schéma : elle sert de légende et de texte pour les lecteurs d'écran.](/schemas/<cours>/<nom>.svg)
```

Quelques règles pour rester lisible :

- la palette d'Excalidraw, une couleur par rôle (les réseaux et les machines en zones pointillées) ;
- le fond transparent (pas de fond blanc : le thème sombre l'inverserait en noir) ;
- des textes de 15 px au moins, et pas plus de 1 000 px de large : au-delà, le texte devient minuscule sur mobile.

Les tests (`backend/tests/test_schemas.py`) vérifient que chaque schéma cité existe, a un résumé, et que chaque source a son export.
