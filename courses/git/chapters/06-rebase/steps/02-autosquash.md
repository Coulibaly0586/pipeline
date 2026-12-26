---
title: Fondre une correction dans son commit, puis livrer
points: 40
checks:
  - name: "main contient l'export"
    run: |-
      git show main:memo.py | grep -c "def exporter"
    expect:
      gt: 0
  - name: "Le titre du Markdown exporté est présent"
    run: |-
      git show main:memo.py | grep -c "# Mes notes"
    expect:
      gt: 0
  - name: "Aucun commit « fixup! » ne reste dans l'historique"
    run: |-
      git log main --format=%s | grep -c "^fixup!"
    expect:
      equals: "0"
  - name: "La correction est fondue dans le commit de l'export"
    run: |-
      git log main --format=%s -S"# Mes notes" | grep -c "Ajouter l'export en Markdown"
    expect:
      gt: 0
hints:
  - "git commit --fixup HEAD crée un commit « fixup! Ajouter l'export en Markdown »."
  - "GIT_SEQUENCE_EDITOR=: accepte la liste proposée par rebase -i sans ouvrir d'éditeur."
---

En relisant, tu veux un titre en tête de l'export. Plutôt qu'un commit « oubli du titre », crée un commit de **correction** du commit d'export :

```bash
sed -i 's|    return "".join(f"- {note}\\n" for note in lister())|    return "# Mes notes\\n\\n" + "".join(f"- {note}\\n" for note in lister())|' memo.py
python3 memo.py exporter
git commit -a --fixup HEAD
git lg                     # « fixup! Ajouter l'export en Markdown »
```

Fonds-le dans son commit avec un rebase interactif. `--autosquash` place et marque le fixup tout seul ; il n'y a plus qu'à accepter la liste :

```bash
GIT_SEQUENCE_EDITOR=: git rebase -i --autosquash main
git lg                     # un seul commit « Ajouter l'export en Markdown », avec le titre
```

> 💡 Sans `GIT_SEQUENCE_EDITOR=:`, Git ouvre la liste dans ton éditeur : tu y verrais `fixup` devant la correction. Enregistre et ferme pour lancer le rebase.

La branche est propre : livre-la. La fusion se fait en avance rapide.

```bash
git switch main
git merge export
git lg
```
