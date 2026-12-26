---
title: Compléter le dernier commit
points: 25
checks:
  - name: "Mémo affiche une aide"
    run: |-
      grep -c "def aide" memo.py
    expect:
      gt: 0
  - name: "Le même commit ajoute l'aide et la documente dans le README"
    run: |-
      git show --name-only --format= "$(git log --format=%H -S'def aide' -1)" | sort | tr '\n' ' '
    expect:
      equals: "README.md memo.py"
hints:
  - "git add README.md puis git commit --amend --no-edit : le fichier rejoint le dernier commit."
  - "Vérifie avec git show --stat HEAD."
---

Ajoute une commande `aide`. Dans `memo.py`, ajoute cette fonction avant le bloc `if __name__ == "__main__":` :

```python
def aide():
    print("Utilisation : memo.py [ajouter TEXTE | supprimer NUMÉRO | aide]")
```

et ce cas, juste après la ligne `if len(sys.argv) > 2 and sys.argv[1] == "ajouter":` et son contenu :

```python
    elif len(sys.argv) == 2 and sys.argv[1] == "aide":
        aide()
```

Commit :

```bash
python3 memo.py aide
git add memo.py
git commit -m "Ajouter la commande aide"
```

Oups : le README ne mentionne pas l'aide. Plutôt qu'un commit « oubli README », **complète** le dernier commit. Ajoute cette ligne au bloc d'utilisation du `README.md` :

```markdown
    python3 memo.py aide
```

```bash
git add README.md
git commit --amend --no-edit
git show --stat HEAD       # un seul commit, deux fichiers
```

> ⚠️ `--amend` remplace le commit par un nouveau (son identifiant change). Sans danger tant que le commit n'a pas été poussé.
