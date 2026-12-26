---
title: Annuler une modification et une préparation
points: 20
checks:
  - name: "memo.py est revenu à son dernier état commité"
    run: |-
      git diff --quiet HEAD -- memo.py
  - name: "Rien n'est en attente"
    run: |-
      git status --porcelain --untracked-files=no
    expect:
      equals: ""
hints:
  - "git restore fichier : revient au contenu de l'index ; git restore --staged : retire de l'index."
---

Abîme Mémo exprès, puis répare-le :

```bash
echo "print('oups')" >> memo.py
git status
git diff
git restore memo.py        # retour au dernier état commité
git status
```

Même chose avec une modification déjà préparée :

```bash
echo "print('oups')" >> memo.py
git add memo.py
git status                 # « Changes to be committed »
git restore --staged memo.py   # retirée de l'index, toujours dans le fichier
git restore memo.py            # puis annulée dans le fichier
git status
```

> 💡 `git status` affiche lui-même ces commandes : il suffit de les lire.
