## Ce qui n'a rien à faire dans le dépôt

| À ignorer | Pourquoi |
|---|---|
| données (`notes.txt`, bases SQLite) | elles changent sans cesse et appartiennent à l'utilisateur |
| fichiers générés (`__pycache__/`, `node_modules/`, `dist/`) | on les recrée à partir du code |
| secrets (`.env`, clés) | un secret commité reste dans l'historique **même après suppression** |

Le fichier `.gitignore`, lui-même commité, liste ces motifs. Il n'agit que sur les fichiers **non suivis** : un fichier déjà commité doit d'abord être retiré avec `git rm --cached`.

> ⚠️ Un secret poussé une seule fois doit être considéré comme **compromis** : on le révoque, on ne se contente pas de le supprimer (cours DevSecOps, chapitre sur les secrets).

## Un commit, une intention

Un commit **atomique** fait une seule chose : facile à relire, à annuler ou à retrouver. « Ajoute la commande supprimer » plutôt que « modifs diverses ».

```
Ajoute la commande supprimer        ← titre : moins de 50 caractères, ce que fait le commit

Les notes sont numérotées à partir    ← corps (facultatif) : pourquoi, pas comment
de 1, comme l'affichage de lister.
```

## Explorer

| Commande | Montre |
|---|---|
| `git log --oneline --graph --all` | tout l'historique, en graphe |
| `git show <commit>` | un commit : message et modifications |
| `git diff HEAD~1` | les changements depuis l'avant-dernier commit |
| `git log -S "texte"` | les commits qui ont ajouté ou retiré ce texte |
| `git blame fichier` | pour chaque ligne, le dernier commit qui l'a touchée |

`HEAD` désigne le commit actuel ; `HEAD~1` son parent, `HEAD~2` le grand-parent.
