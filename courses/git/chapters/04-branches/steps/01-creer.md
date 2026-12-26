---
title: Développer la recherche sur une branche
points: 30
checks:
  - name: "La branche recherche existe"
    run: |-
      git rev-parse --verify -q refs/heads/recherche
  - name: "Sur cette branche, Mémo sait rechercher"
    run: |-
      git show recherche:memo.py | grep -c "def rechercher"
    expect:
      gt: 0
hints:
  - "git switch -c recherche crée la branche ET s'y place."
  - "git branch montre une * devant la branche actuelle."
---

Crée une branche pour la nouvelle fonctionnalité :

```bash
git switch -c recherche
git branch
```

Ajoute la fonction dans `memo.py`, avant `def aide():` :

```python
def rechercher(mot):
    """Les notes qui contiennent `mot`, sans tenir compte des majuscules."""
    return [note for note in lister() if mot.lower() in note.lower()]
```

et la commande, juste avant la ligne `    else:` du bloc principal :

```python
    elif len(sys.argv) == 3 and sys.argv[1] == "rechercher":
        for note in rechercher(sys.argv[2]):
            print(note)
```

```bash
python3 memo.py ajouter "Réviser les branches Git"
python3 memo.py rechercher git
git commit -am "Ajouter la commande rechercher"
git lg
```

Reviens sur `main` : la recherche n'y existe pas encore.

```bash
git switch main
grep -c rechercher memo.py   # 0
```
