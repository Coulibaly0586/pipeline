---
title: Publier Mémo sur un dépôt distant
points: 30
checks:
  - name: "Le dépôt distant origin est ~/depots/memo.git"
    run: |-
      git remote get-url origin
    expect:
      matches: "depots/memo\\.git$"
  - name: "main suit origin/main"
    run: |-
      git rev-parse --abbrev-ref main@{upstream}
    expect:
      equals: "origin/main"
  - name: "Le dépôt distant a reçu l'historique de main, depuis le premier commit"
    run: |-
      git --git-dir="$HOME/depots/memo.git" merge-base --is-ancestor "$(git rev-list --max-parents=0 main | head -n 1)" main
hints:
  - "git init --bare crée un dépôt sans dossier de travail : c'est ce qu'héberge GitHub."
  - "-u (ou --set-upstream) retient origin/main : ensuite, git push et git pull suffisent."
---

Crée le « serveur » : un dépôt nu, sans dossier de travail.

```bash
git init --bare ~/depots/memo.git
```

Déclare-le comme dépôt distant de Mémo, puis publie `main` :

```bash
cd ~/memo-git
git remote add origin ~/depots/memo.git
git remote -v
git push -u origin main
git status                 # « Your branch is up to date with 'origin/main' »
git lg                     # origin/main apparaît à côté de main
```

Avec GitHub, seule l'adresse changerait : `git remote add origin git@github.com:toi/memo.git`.
