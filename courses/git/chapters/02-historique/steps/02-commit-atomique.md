---
title: Un commit pour une fonctionnalité
points: 30
checks:
  - name: "Mémo sait supprimer une note"
    run: |-
      grep -c "def supprimer" memo.py
    expect:
      gt: 0
  - name: "Le commit qui l'ajoute le dit dans son message"
    run: |-
      git log --format=%s -S"def supprimer" | grep -ci "supprimer"
    expect:
      gt: 0
  - name: "Rien n'est en attente"
    run: |-
      git status --porcelain --untracked-files=no
    expect:
      equals: ""
hints:
  - "git log -S\"def supprimer\" retrouve le commit qui a ajouté cette ligne."
---

Ajoute une commande `supprimer`. Le nouveau `memo.py` :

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


def supprimer(numero):
    """Supprime la note numéro `numero` (à partir de 1, comme l'affichage)."""
    notes = lister()
    del notes[numero - 1]
    CARNET.write_text("".join(note + "\n" for note in notes), encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "ajouter":
        ajouter(" ".join(sys.argv[2:]))
    elif len(sys.argv) == 3 and sys.argv[1] == "supprimer":
        supprimer(int(sys.argv[2]))
    else:
        for numero, note in enumerate(lister(), 1):
            print(f"{numero}. {note}")
```

Essaie-la, relis ta modification, puis enregistre-la dans **un seul** commit :

```bash
python3 memo.py ajouter "Note à supprimer"
python3 memo.py supprimer 2
python3 memo.py
git diff
git add memo.py
git commit -m "Ajouter la commande supprimer"
```
