# Le blog : écrire un article

Le blog réunit des **erreurs vécues** et des **conseils du terrain**, courts et pratiques. Chaque article est un fichier Markdown dans `courses/blog/`, versionné et relu comme les cours. Il apparaît sur `/blog`, dans la recherche du site, et sur la page du chapitre qu'il cite (« Erreurs et conseils du blog »).

## Le fichier

Le nom du fichier donne l'adresse : `courses/blog/nginx-504-conteneur-recree.md` → `/blog/nginx-504-conteneur-recree` (minuscules, chiffres et tirets).

```markdown
---
title: "nginx renvoie 504 alors que l'application est arrêtée"
date: 2026-12-28
type: erreur                 # erreur ou conseil
resume: "Deux phrases, pour la carte de la liste et les moteurs de recherche (220 caractères au plus)."
cours: reseau                # le cours lié : son logo, sa couleur, « pour aller plus loin »
chapitre: 04-http            # facultatif : le chapitre qui explique la notion
tags: [nginx, docker, dns]
auteur: Seydou Coulibaly
raconte_par: Camille         # facultatif : l'histoire vient de quelqu'un d'autre
symptome: "upstream timed out (110: Connection timed out) while connecting to upstream"
---

## Le symptôme
…

## La cause
…

## La solution
…

## Pour éviter que ça revienne
…
```

## Les règles (vérifiées par `python -m app.content.validate`)

- Un article **erreur** donne le message exact dans `symptome` (on le cherche tel quel dans Google), et contient les quatre sections, dans cet ordre : *Le symptôme*, *La cause*, *La solution*, *Pour éviter que ça revienne*.
- Un article **conseil** a un plan libre.
- `cours` (et `chapitre`, s'il est donné) doivent exister.

## Le ton

- Court : on lit un article en deux ou trois minutes.
- Des commandes à copier, pas de la prose.
- Sans reproche : on décrit ce qui, dans le système, a rendu l'erreur possible, pas qui l'a faite.
