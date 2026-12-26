---
title: Ignorer les données et les fichiers générés
points: 30
checks:
  - name: "Le .gitignore est commité"
    run: |-
      git ls-files --error-unmatch .gitignore
  - name: "notes.txt et .env sont ignorés"
    run: |-
      git check-ignore -q notes.txt && git check-ignore -q .env
  - name: "Les caches Python sont ignorés"
    run: |-
      git check-ignore -q __pycache__/memo.cpython-312.pyc
  - name: "Aucune donnée n'est suivie par Git"
    run: |-
      git ls-files notes.txt | wc -l
    expect:
      equals: "0"
hints:
  - "git check-ignore -v notes.txt dit quelle ligne du .gitignore ignore le fichier."
  - "Si notes.txt a été commité par erreur : git rm --cached notes.txt"
---

Crée le fichier `.gitignore` à la racine du projet :

```gitignore
# Données de l'utilisateur
notes.txt

# Fichiers générés par Python
__pycache__/
*.pyc

# Secrets
.env
```

```bash
git status                 # notes.txt a disparu des fichiers non suivis
git check-ignore -v notes.txt
git add .gitignore
git commit -m "Ignorer les notes, les caches Python et les secrets"
```

> 💡 Si `notes.txt` avait déjà été commité, il resterait suivi malgré le `.gitignore` : `git rm --cached notes.txt` le retire du dépôt sans l'effacer de ton disque.
