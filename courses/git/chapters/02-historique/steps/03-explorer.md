---
title: Explorer l'historique
points: 20
checks:
  - name: "L'alias git lg affiche l'historique en graphe"
    run: |-
      git config --global alias.lg
    expect:
      contains: "--graph"
  - name: "Au moins 4 commits dans l'historique"
    run: |-
      git rev-list --count HEAD
    expect:
      gt: 3
hints:
  - "Un alias Git s'écrit sans le mot git : git config --global alias.lg \"log --oneline --graph --decorate --all\""
---

Parcours l'historique de Mémo :

```bash
git log --oneline
git show HEAD              # le dernier commit : message et modifications
git show HEAD~1 --stat     # l'avant-dernier : seulement les fichiers touchés
git diff HEAD~2 HEAD       # tout ce qui a changé en deux commits
git log -S "def supprimer" --oneline
git blame memo.py
```

Un historique en graphe sera bien utile avec les branches. Crée un alias :

```bash
git config --global alias.lg "log --oneline --graph --decorate --all"
git lg
```
