## Pourquoi Git

Sans outil, on finit avec `memo_v2_final_VRAI.py`. Git enregistre **l'historique complet** d'un projet : qui a changé quoi, quand et pourquoi. On peut revenir à n'importe quel état, travailler à plusieurs sans s'écraser, et chaque outil DevOps (CI/CD, GitOps, Terraform) part d'un dépôt Git.

## Les trois zones

```
dossier de travail  ──git add──►  index (staging)  ──git commit──►  dépôt (.git)
   tes fichiers                     ce qui partira                    l'historique
                                    dans le prochain commit
```

- Un **commit** est une photo complète du projet, avec un auteur, une date, un message et un lien vers le commit précédent.
- L'**index** permet de choisir précisément ce qui part dans le commit : tout ce qui est modifié n'est pas forcément prêt.
- Tout vit dans le dossier caché `.git` : le supprimer, c'est perdre l'historique.

## Les commandes du quotidien

| Commande | Rôle |
|---|---|
| `git status` | l'état : modifié, préparé, non suivi |
| `git diff` | ce qui a changé et n'est pas encore préparé |
| `git diff --staged` | ce qui partira dans le prochain commit |
| `git add fichier` | préparer un fichier |
| `git commit -m "…"` | enregistrer ce qui est préparé |
| `git log --oneline` | l'historique, un commit par ligne |

> 💡 Prends l'habitude de lancer `git status` avant et après chaque commande : Git dit presque toujours quoi faire ensuite.
