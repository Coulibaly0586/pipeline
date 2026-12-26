## Quelle commande pour quelle erreur

| Situation | Commande | Historique |
|---|---|---|
| J'ai modifié un fichier, je veux revenir au dernier commit | `git restore fichier` | intact |
| J'ai fait `git add` par erreur | `git restore --staged fichier` | intact |
| J'ai oublié un fichier ou fait une faute dans le dernier commit | `git commit --amend` | **réécrit** (le dernier commit) |
| Un commit déjà poussé est mauvais | `git revert <commit>` | un nouveau commit qui fait l'inverse |
| Je veux effacer des commits locaux | `git reset` | **réécrit** |

## La règle d'or

> ⚠️ On ne réécrit **jamais** un historique déjà partagé (`--amend`, `reset`, `rebase` sur des commits poussés). Les collègues ont ces commits : leur historique et le tien divergent, et le prochain `git pull` tourne au casse-tête. Pour un commit partagé, c'est `git revert`.

## Les trois reset

| | Commits | Index | Fichiers |
|---|---|---|---|
| `git reset --soft HEAD~1` | annulés | gardé | gardés |
| `git reset HEAD~1` (mixed) | annulés | vidé | gardés |
| `git reset --hard HEAD~1` | annulés | vidé | **écrasés** |

`--hard` est la seule commande Git qui détruit du travail **non commité**, sans retour possible.

## Le filet : le reflog

Git note chaque déplacement de `HEAD` pendant 90 jours. Un commit « perdu » après un reset ou un rebase raté se retrouve avec `git reflog`, puis `git reset --hard <commit>` ou `git branch sauvetage <commit>`.
