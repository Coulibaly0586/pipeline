---
title: Résoudre le conflit
points: 40
checks:
  - name: "Les notes sont triées ET les lignes vides ignorées"
    run: |-
      git show main:memo.py | grep -c 'return sorted(n for n in CARNET.read_text(encoding="utf-8").splitlines() if n.strip())'
    expect:
      gt: 0
  - name: "Aucun marqueur de conflit ne reste"
    run: |-
      git show main:memo.py | grep -cE '^(<<<<<<<|=======|>>>>>>>)'
    expect:
      equals: "0"
  - name: "Un commit de fusion réunit tri et main"
    run: |-
      git log main --merges --format=%s | grep -c "tri"
    expect:
      gt: 0
  - name: "Mémo fonctionne toujours"
    run: |-
      python3 -B -c "import memo; print(memo.lister.__name__)"
    expect:
      equals: "lister"
hints:
  - "Supprime les TROIS lignes de marqueurs : <<<<<<<, ======= et >>>>>>>."
  - "Après avoir corrigé le fichier : git add memo.py, puis git commit."
---

Fusionne `tri` dans `main` :

```bash
git merge tri
```

```
CONFLICT (content): Merge conflict in memo.py
Automatic merge failed; fix conflicts and then commit the result.
```

```bash
git status                 # memo.py : both modified
git diff
```

Ouvre `memo.py` : dans `lister()`, Git a mis les deux versions entre des marqueurs. On veut **les deux** idées. Remplace tout le bloc, des `<<<<<<<` jusqu'aux `>>>>>>>` inclus, par cette ligne :

```python
    return sorted(n for n in CARNET.read_text(encoding="utf-8").splitlines() if n.strip())
```

Vérifie, puis termine la fusion :

```bash
grep -nE '^(<<<<<<<|=======|>>>>>>>)' memo.py   # plus rien
python3 memo.py
git add memo.py
git commit --no-edit       # message proposé : Merge branch 'tri'
git lg                     # le commit de fusion et ses deux parents
```
