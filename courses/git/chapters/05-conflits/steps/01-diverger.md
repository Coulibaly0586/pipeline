---
title: Deux branches touchent la même ligne
points: 25
checks:
  - name: "Sur la branche tri, les notes sont triées"
    run: |-
      git show tri:memo.py | grep -c "return sorted(CARNET"
    expect:
      gt: 0
  - name: "Sur main, les lignes vides sont ignorées (même ligne modifiée)"
    run: |-
      git log main --format=%s | grep -c "Ignorer les lignes vides"
    expect:
      gt: 0
hints:
  - "Les deux commits doivent être sur des branches différentes : vérifie avec git lg."
---

Deux idées en parallèle, sur **la même ligne** de `lister()`. D'abord sur une branche `tri` :

```bash
git switch -c tri
sed -i 's|    return CARNET.read_text(encoding="utf-8").splitlines()|    return sorted(CARNET.read_text(encoding="utf-8").splitlines())|' memo.py
git diff
git commit -am "Trier les notes par ordre alphabétique"
```

Pendant ce temps, sur `main` :

```bash
git switch main
sed -i 's|    return CARNET.read_text(encoding="utf-8").splitlines()|    return [n for n in CARNET.read_text(encoding="utf-8").splitlines() if n.strip()]|' memo.py
git diff
git commit -am "Ignorer les lignes vides du carnet"
git lg                     # deux branches qui divergent
```
