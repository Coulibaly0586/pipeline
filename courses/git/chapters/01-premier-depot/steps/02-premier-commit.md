---
title: Le premier commit de Mémo
points: 35
checks:
  - name: "~/memo-git est un dépôt Git sur la branche main"
    run: |-
      git branch --show-current
    expect:
      equals: "main"
  - name: "memo.py et README.md sont suivis par Git"
    run: |-
      git ls-files memo.py README.md | wc -l
    expect:
      equals: "2"
  - name: "Au moins un commit"
    run: |-
      git rev-list --count HEAD
    expect:
      gt: 0
hints:
  - "git init se lance DANS le dossier ~/memo-git."
  - "Un fichier n'entre dans le commit qu'après git add."
---

Mémo est un carnet de notes en ligne de commande. Crée-le dans `~/memo-git` :

```bash
cd ~/memo-git
git init
```

Le fichier `memo.py` :

```python
"""Mémo : un carnet de notes en ligne de commande."""
import sys
from pathlib import Path

CARNET = Path("notes.txt")


def ajouter(texte):
    with CARNET.open("a", encoding="utf-8") as fichier:
        fichier.write(texte + "\n")


def lister():
    if not CARNET.exists():
        return []
    return CARNET.read_text(encoding="utf-8").splitlines()


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "ajouter":
        ajouter(" ".join(sys.argv[2:]))
    else:
        for numero, note in enumerate(lister(), 1):
            print(f"{numero}. {note}")
```

Et un `README.md` :

```markdown
# Mémo

Un carnet de notes en ligne de commande.
```

Observe chaque étape avec `git status` :

```bash
git status                 # deux fichiers « non suivis »
git add memo.py README.md
git status                 # prêts à partir dans le commit
git commit -m "Mémo : ajouter et lister des notes"
git log --oneline
```

> 💡 Un bon message de commit dit **ce que fait** le commit, à l'impératif ou à l'infinitif, en une ligne : il se relira dans un an.
