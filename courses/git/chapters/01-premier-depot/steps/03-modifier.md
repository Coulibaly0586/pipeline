---
title: Modifier, comparer, enregistrer
points: 25
checks:
  - name: "Le README explique comment utiliser Mémo"
    run: |-
      grep -c "## Utilisation" README.md
    expect:
      gt: 0
  - name: "Cette modification est enregistrée dans un deuxième commit"
    run: |-
      git rev-list --count HEAD
    expect:
      gt: 1
  - name: "Rien n'est en attente : tout ce qui est suivi est commité"
    run: |-
      git status --porcelain --untracked-files=no
    expect:
      equals: ""
hints:
  - "git diff montre la modification AVANT git add ; git diff --staged, APRÈS."
---

Ajoute une section à la fin du `README.md` :

```markdown
## Utilisation

    python3 memo.py ajouter "Acheter du pain"
    python3 memo.py
```

Puis regarde ce que Git en voit, avant et après l'avoir préparée :

```bash
git status
git diff                   # la ligne ajoutée, en vert
git add README.md
git diff                   # plus rien : la modification est dans l'index
git diff --staged          # elle est ici
git commit -m "README : expliquer comment utiliser Mémo"
git log --oneline
```

Essaie Mémo :

```bash
python3 memo.py ajouter "Apprendre Git"
python3 memo.py
git status
```

`notes.txt` apparaît comme **non suivi** : ce sont tes données, pas le code. Le prochain chapitre apprend à le dire à Git.
