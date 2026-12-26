## Le commit de fusion

Quand `main` et la branche ont **toutes les deux** avancé, l'avance rapide est impossible. Git crée un **commit de fusion**, qui a deux parents :

```
     A ── B ── E ─────── M   ◄ main
           \            /
            C ── D ────     ◄ tri
```

Si les deux côtés ont touché des endroits différents, Git combine tout seul. S'ils ont modifié **les mêmes lignes**, il ne devine pas : c'est un **conflit**, et il te demande de choisir.

## Lire un conflit

```
<<<<<<< HEAD
    return [n for n in lignes if n.strip()]      ← ta version (la branche actuelle)
=======
    return sorted(lignes)                         ← la version de la branche fusionnée
>>>>>>> tri
```

Résoudre, c'est écrire la bonne version (souvent un mélange des deux), **supprimer les trois marqueurs**, puis `git add` et `git commit`.

> ⚠️ Un marqueur oublié (`<<<<<<<`) part dans le commit, et le programme plante. Toujours relire, et lancer les tests, avant de valider la fusion.

## Les commandes

| Commande | Rôle |
|---|---|
| `git status` | les fichiers en conflit (« both modified ») |
| `git diff` | les conflits, côte à côte |
| `git add fichier` | marquer le conflit de ce fichier comme résolu |
| `git commit` | terminer la fusion |
| `git merge --abort` | tout annuler, revenir à l'état d'avant la fusion |

> 💡 VS Code affiche des boutons au-dessus de chaque conflit (« Accept Current », « Accept Incoming », « Accept Both ») : pratique, mais relis toujours le résultat.
