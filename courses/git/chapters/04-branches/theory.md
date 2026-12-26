## Une branche n'est qu'un pointeur

Une branche est une étiquette qui pointe vers un commit, et avance toute seule à chaque nouveau commit. `HEAD` indique la branche sur laquelle tu travailles. Créer une branche ne copie rien : c'est instantané, même sur un énorme projet.

```
          A ── B ── C          ◄ main
                     \
                      D ── E   ◄ recherche ◄ HEAD
```

Pourquoi des branches : développer une fonctionnalité sans casser `main`, essayer une idée et l'abandonner, faire relire son travail avant de le fusionner (une *pull request*, chapitre 8).

## Les commandes

| Commande | Rôle |
|---|---|
| `git switch -c nom` | créer une branche et y aller |
| `git switch nom` | changer de branche |
| `git branch` | lister les branches (`*` = la branche actuelle) |
| `git merge nom` | fusionner `nom` dans la branche actuelle |
| `git branch -d nom` | supprimer une branche fusionnée (`-D` : même non fusionnée) |

> 💡 `git switch` et `git restore` (2019) remplacent les deux usages de l'ancien `git checkout`, qui se croise encore partout dans la documentation.

## La fusion en avance rapide

Si `main` n'a pas bougé depuis la création de la branche, fusionner revient à **avancer l'étiquette** `main` jusqu'au bout de la branche : pas de nouveau commit, un historique linéaire. C'est le *fast-forward*. Quand les deux ont avancé, Git crée un commit de fusion (chapitre 5).

## Changer de branche avec des modifications en cours

Git refuse de changer de branche si tes modifications non commitées seraient écrasées. Commite-les, ou mets-les de côté avec `git stash` (chapitre 8).
