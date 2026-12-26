## Un dépôt distant

GitHub, GitLab ou un serveur de l'entreprise hébergent une copie du dépôt que toute l'équipe partage. Chacun a **son propre dépôt complet** en local, avec tout l'historique : on travaille hors ligne, et on synchronise quand on veut.

```
ton dépôt ──git push──►  origin (GitHub)  ◄──git push── dépôt du collègue
          ◄──git pull──                    ──git pull──►
```

Dans ce chapitre, le dépôt distant est un dossier de ta machine, `~/depots/memo.git`, créé avec `git init --bare` (un dépôt sans dossier de travail, exactement ce que GitHub stocke). Les commandes sont **les mêmes** qu'avec une adresse GitHub.

## Les commandes

| Commande | Rôle |
|---|---|
| `git remote add origin <adresse>` | déclarer le dépôt distant, nommé `origin` par convention |
| `git push -u origin main` | envoyer `main`, et retenir `origin/main` comme branche de suivi |
| `git fetch` | télécharger les nouveautés, **sans** toucher à tes fichiers |
| `git pull` | `fetch` puis fusionner `origin/main` dans `main` |
| `git clone <adresse>` | copier un dépôt distant, avec tout son historique |

`origin/main` est la photo locale de `main` sur le serveur, mise à jour à chaque `fetch` : `git status` s'en sert pour dire « ta branche a 2 commits d'avance ».

## Le push refusé

```
! [rejected]  main -> main (fetch first)
```

Quelqu'un a poussé avant toi : le serveur a des commits que tu n'as pas. Git refuse d'écraser leur travail. Solution : `git pull` (et résoudre les conflits éventuels), puis `git push`.

> ⚠️ `git push --force` écrase le travail des autres. À réserver à ta propre branche, et jamais sur `main`. `--force-with-lease` refuse au moins d'écraser des commits que tu n'as pas vus.
