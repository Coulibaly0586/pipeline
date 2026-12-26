---
title: Le flux d'une pull request
points: 30
checks:
  - name: "La branche version a été poussée sur le dépôt distant"
    run: |-
      git ls-remote --heads origin version
    expect:
      contains: "refs/heads/version"
  - name: "main affiche sa version"
    run: |-
      git show main:memo.py | grep -cE '^__version__ = "[0-9]+\.[0-9]+\.[0-9]+"'
    expect:
      gt: 0
  - name: "La branche est fusionnée avec un commit de fusion, comme une pull request"
    run: |-
      git log main --merges --format=%s | grep -c "version"
    expect:
      gt: 0
  - name: "Le dépôt distant a reçu la fusion"
    run: |-
      git --git-dir="$HOME/depots/memo.git" show main:memo.py | grep -c "__version__"
    expect:
      gt: 0
hints:
  - "git merge --no-ff crée un commit de fusion même quand l'avance rapide serait possible."
---

Pars de `main` à jour, sur une branche dédiée :

```bash
cd ~/memo-git
git switch main
git pull
git switch -c version
```

Ajoute, sous la ligne `CARNET = Path("notes.txt")` de `memo.py` :

```python
__version__ = "1.0.0"
```

et la commande, juste avant la ligne `    else:` du bloc principal :

```python
    elif len(sys.argv) == 2 and sys.argv[1] == "--version":
        print(__version__)
```

```bash
python3 memo.py --version
git commit -am "Afficher la version de Mémo"
git push -u origin version
```

Sur GitHub, tu ouvrirais maintenant une **pull request** ; la CI et un collègue l'approuveraient. Ici, fais la fusion comme le bouton « Merge pull request », avec un commit de fusion :

```bash
git switch main
git merge --no-ff version -m "Merge branch 'version' : afficher la version"
git push
git lg
```
