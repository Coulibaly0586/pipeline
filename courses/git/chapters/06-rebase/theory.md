## Fusionner ou rebaser

Quand `main` a avancé pendant que tu travaillais sur une branche, deux façons de les réunir :

```
merge : un commit de fusion           rebase : la branche rejouée au-dessus de main

  A ── B ── E ──── M  ◄ main            A ── B ── E ── C' ── D'  ◄ export
        \         /
         C ── D ──    ◄ export
```

- **merge** garde l'histoire telle qu'elle s'est passée, avec ses embranchements.
- **rebase** rejoue tes commits (C, D) un par un au-dessus de `main` : ce sont de **nouveaux** commits (C', D'), et l'historique devient une ligne droite, facile à lire. Une fusion ensuite se fait en avance rapide.

## Nettoyer avant de partager

Les « oups, typo » et « vraiment corrigé cette fois » polluent l'historique. Avant de partager une branche :

| Commande | Effet |
|---|---|
| `git commit --fixup <commit>` | un commit marqué « fixup! … », à fondre dans `<commit>` |
| `git rebase -i --autosquash main` | rejoue la branche en fondant les fixup dans leur commit |
| `git rebase -i main` | éditer la liste : réordonner, fusionner (`squash`), renommer (`reword`), supprimer (`drop`) |

En cas de conflit pendant un rebase : on corrige, `git add`, puis `git rebase --continue` ; ou `git rebase --abort` pour tout annuler.

> ⚠️ Même règle que pour `--amend` : on ne rebase **que des commits pas encore partagés**. Rebaser une branche déjà poussée oblige à un `push --force` et casse le travail de ceux qui l'ont récupérée.
