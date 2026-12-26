---
title: Un collègue contribue
points: 30
checks:
  - name: "Le collègue a cloné le dépôt dans ~/collegue/memo"
    run: |-
      git -C "$HOME/collegue/memo" remote get-url origin
    expect:
      matches: "depots/memo\\.git$"
  - name: "Le dépôt distant a reçu un commit du collègue"
    run: |-
      git --git-dir="$HOME/depots/memo.git" log main --format=%an
    expect:
      contains: "Camille"
hints:
  - "git -c user.name=… ne vaut que pour une commande ; git config sans --global, pour un seul dépôt."
---

Simule un collègue, Camille, sur la même machine : un deuxième clone, avec sa propre identité (configurée **pour ce dépôt seulement**, sans `--global`).

```bash
git clone ~/depots/memo.git ~/collegue/memo
cd ~/collegue/memo
git config user.name "Camille"
git config user.email "camille@exemple.fr"
git log --oneline          # tout l'historique, déjà là
```

Camille ajoute une section au README et la publie :

```bash
printf '\n## Contributeurs\n\n- Camille\n' >> README.md
git commit -am "README : ajouter les contributeurs"
git push
```

Retourne dans ton dépôt : il ne sait encore rien de ce commit.

```bash
cd ~/memo-git
git status                 # « up to date »… avec l'ancienne photo d'origin/main
```
