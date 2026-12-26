---
title: Abandonner une fusion qui tourne mal
points: 15
checks:
  - name: "Aucune fusion n'est en cours"
    run: |-
      test -d .git && test ! -f .git/MERGE_HEAD
  - name: "La branche conflit a bien été créée, mais pas fusionnée"
    run: |-
      git rev-parse --verify -q refs/heads/conflit > /dev/null && ! git merge-base --is-ancestor conflit main
hints:
  - "git merge --abort remet tout comme avant le git merge."
---

Parfois, un conflit est trop gros pour être résolu tout de suite. Provoque-en un :

```bash
git switch -c conflit
sed -i 's|CARNET = Path("notes.txt")|CARNET = Path("carnet.txt")|' memo.py
git commit -am "Renommer le carnet"
git switch main
sed -i 's|CARNET = Path("notes.txt")|CARNET = Path("mes-notes.txt")|' memo.py
git commit -am "Renommer le carnet autrement"
git merge conflit          # conflit
```

Plutôt que de le résoudre, abandonne :

```bash
git merge --abort
git status                 # propre, comme avant la fusion
```

Et annule le renommage sur `main`, qui n'était qu'un exercice :

```bash
git revert HEAD --no-edit
grep CARNET memo.py        # de nouveau notes.txt
```
