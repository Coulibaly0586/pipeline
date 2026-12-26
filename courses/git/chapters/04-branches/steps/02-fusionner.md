---
title: Fusionner en avance rapide
points: 30
checks:
  - name: "main contient la recherche"
    run: |-
      git show main:memo.py | grep -c "def rechercher"
    expect:
      gt: 0
  - name: "La branche recherche est entièrement fusionnée dans main"
    run: |-
      git merge-base --is-ancestor recherche main
  - name: "Fusion en avance rapide : aucun commit de fusion pour cette branche"
    run: |-
      git log main --merges --format=%s | grep -c "Merge branch 'recherche'"
    expect:
      equals: "0"
hints:
  - "La fusion se lance DEPUIS la branche qui reçoit : git switch main, puis git merge recherche."
---

Depuis `main`, fusionne la branche :

```bash
git switch main
git merge recherche
```

Git répond `Fast-forward` : `main` n'avait pas bougé, il a simplement avancé jusqu'au commit de `recherche`. Aucun commit de fusion, l'historique reste une ligne droite.

```bash
git lg
python3 memo.py rechercher git
```

La branche a fait son travail. Garde-la pour l'instant : la vérification s'en sert.
