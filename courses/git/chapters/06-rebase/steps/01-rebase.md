---
title: Rejouer une branche au-dessus de main
points: 40
checks:
  - name: "Sur la branche export, Mémo sait exporter en Markdown"
    run: |-
      git show export:memo.py | grep -c "def exporter"
    expect:
      gt: 0
  - name: "La branche est rejouée au-dessus du commit de licence de main (rebasée)"
    run: |-
      git merge-base --is-ancestor "$(git log main --format=%H --grep='README : préciser la licence' -1)" export
  - name: "Aucun commit de fusion entre main et export : l'historique est linéaire"
    run: |-
      git rev-parse --verify -q refs/heads/export > /dev/null && git rev-list --merges --count main..export
    expect:
      equals: "0"
hints:
  - "Le rebase se lance DEPUIS la branche à rejouer : git switch export, puis git rebase main."
---

Une nouvelle branche pour exporter les notes :

```bash
git switch -c export
```

Ajoute la fonction dans `memo.py`, avant `def aide():` :

```python
def exporter():
    """Les notes au format Markdown, une liste à puces."""
    return "".join(f"- {note}\n" for note in lister())
```

et la commande, juste avant la ligne `    else:` du bloc principal :

```python
    elif len(sys.argv) == 2 and sys.argv[1] == "exporter":
        print(exporter(), end="")
```

```bash
python3 memo.py exporter
git commit -am "Ajouter l'export en Markdown"
```

Pendant ce temps, `main` avance :

```bash
git switch main
echo "Licence : MIT" >> README.md
git commit -am "README : préciser la licence"
git lg                     # main et export ont divergé
```

Plutôt qu'un commit de fusion, rejoue `export` au-dessus de `main` :

```bash
git switch export
git rebase main
git lg                     # une seule ligne droite
```
