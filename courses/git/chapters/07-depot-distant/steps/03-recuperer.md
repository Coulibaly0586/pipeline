---
title: Récupérer le travail de l'équipe
points: 20
checks:
  - name: "Ton main contient le commit de Camille"
    run: |-
      git log main --format=%an
    expect:
      contains: "Camille"
  - name: "main et origin/main sont synchronisés"
    run: |-
      git rev-list --left-right --count main...origin/main
    expect:
      matches: "^0\\s+0$"
hints:
  - "git fetch télécharge, git pull télécharge ET fusionne."
---

D'abord regarder, sans rien toucher :

```bash
git fetch
git status                 # « Your branch is behind 'origin/main' by 1 commit »
git log --oneline main..origin/main   # ce qui va arriver
git diff main origin/main
```

Puis récupérer :

```bash
git pull
git lg
cat README.md
```

`main` n'avait pas bougé : le `pull` s'est fait en avance rapide. Si tu avais commité de ton côté entre-temps, il aurait créé un commit de fusion, ou rejoué tes commits avec `git pull --rebase`.
