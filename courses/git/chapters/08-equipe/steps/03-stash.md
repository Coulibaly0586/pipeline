---
title: Une urgence au milieu d'un travail
points: 20
checks:
  - name: "La correction urgente est publiée en version 1.0.1"
    run: |-
      git ls-remote --tags origin v1.0.1
    expect:
      contains: "refs/tags/v1.0.1"
  - name: "Le travail mis de côté est revenu et commité"
    run: |-
      git show main:memo.py | grep -c "def compter"
    expect:
      gt: 0
  - name: "Plus rien dans le stash"
    run: |-
      test -d .git && git stash list | wc -l
    expect:
      equals: "0"
hints:
  - "git stash range les modifications non commitées ; git stash pop les ressort."
---

Tu commences une commande `compter`. Ajoute à `memo.py`, avant `def aide():` :

```python
def compter():
    return len(lister())
```

Urgence : `supprimer` plante sur un numéro qui n'existe pas. Ton travail n'est pas fini, ne le commite pas : mets-le de côté.

```bash
git status                 # memo.py modifié
git stash
git status                 # propre
```

Corrige le bug. Dans `supprimer()`, remplace la ligne `del notes[numero - 1]` par :

```python
    if not 1 <= numero <= len(notes):
        sys.exit(f"Pas de note numéro {numero}")
    del notes[numero - 1]
```

```bash
python3 memo.py supprimer 99      # message clair, plus de plantage
sed -i 's|__version__ = "1.0.0"|__version__ = "1.0.1"|' memo.py
git commit -am "Corriger supprimer avec un numéro inexistant"
git tag -a v1.0.1 -m "Mémo 1.0.1 : correction de supprimer"
git push && git push origin v1.0.1
```

Reprends ton travail :

```bash
git stash pop
git diff                   # compter() est revenue
git commit -am "Ajouter la fonction compter"
git push
git lg
```

Mémo a un historique complet, des branches, une contributrice et deux versions publiées. Bravo : c'est exactement le quotidien d'une équipe. Reste le **projet final** : livrer seul la version 1.1.0.
