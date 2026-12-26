## La demande

La version 1.1.0 de Mémo doit sortir avec une nouvelle commande : **`modifier`**, qui remplace le texte d'une note. Pendant que tu la développes, Camille travaille sur une autre fonction, dans le même fichier. À toi de livrer la version proprement.

Tu travailles dans `~/memo-git`, avec le dépôt distant `~/depots/memo.git` et le clone de Camille `~/collegue/memo` (chapitre 7).

## Ce que fait Camille

Pendant ton travail (au moment que tu veux, mais **avant** d'intégrer ta branche), joue le rôle de Camille avec ce script : il ajoute sa fonction `derniere` (la dernière note) dans `memo.py` et la publie.

```bash
cd ~/collegue/memo
git pull -q
sed -i 's/^if __name__ == "__main__":/def derniere():\n    notes = lister()\n    return notes[-1] if notes else None\n\n\nif __name__ == "__main__":/' memo.py
git -c user.name="Camille" -c user.email="camille@example.com" commit -qam "Ajouter la fonction derniere"
git push -q
cd ~/memo-git
```

Si ta fonction est au même endroit que la sienne, Git ne saura pas choisir seul : c'est voulu.

## Les règles du jeu

- Aucune commande n'est donnée pour ta partie : tout a été vu dans les chapitres 1 à 8.
- Les vérifications regardent le **résultat** dans les dépôts, pas la façon d'y arriver.
- Le travail de Camille ne doit pas être perdu.

| Exigence | Chapitre |
|---|---|
| branche, commits | 2, 4 |
| conflit | 5 |
| dépôt distant | 7 |
| fusion façon pull request, tag annoté | 8 |

> 💡 Pour un portfolio : un historique propre se lit comme un récit. Montre `git log --graph --oneline` de ton projet, et explique comment tu as résolu le conflit.
