Une solution possible : celle du banc d'essai, appliquée et vérifiée automatiquement à chaque modification du cours. La tienne peut être différente et tout aussi juste : ce sont les vérifications qui comptent.

## Les choix importants

- La branche `modifier` part de `main` à jour, avec un commit pour la fonction et un pour la commande.
- Le conflit se résout en gardant la version de `main` (avec `derniere`) et en remettant `modifier` par-dessus.
- La fusion se fait avec `--no-ff`, comme une pull request ; le tag est annoté puis poussé à part.

## Les commandes

```bash
git switch main && git pull
git switch -c modifier
# … la fonction modifier dans memo.py, puis :
git commit -am "Ajouter la fonction modifier"
# … la commande dans le bloc if __name__ == "__main__", puis :
git commit -am "Ajouter la commande modifier"
git push -u origin modifier

# Camille publie sa fonction (le script du contexte), puis l'intégration :
git switch main && git pull
git merge --no-ff modifier -m "Fusionner la branche modifier (pull request)"
# Conflit : garder les deux fonctions, l'une après l'autre, puis
git add memo.py && git commit --no-edit && git push

# La version : __version__ = "1.1.0" et une section 1.1.0 dans CHANGELOG.md
git commit -am "Version 1.1.0"
git tag -a v1.1.0 -m "Mémo 1.1.0 : modifier une note"
git push && git push origin v1.1.0
```

## Le code

```python
def modifier(numero, texte):
    """Remplace le texte de la note numéro `numero` (à partir de 1)."""
    notes = lister()
    if not 1 <= numero <= len(notes):
        sys.exit(f"Pas de note numéro {numero}")
    notes[numero - 1] = texte
    CARNET.write_text("".join(note + "\n" for note in notes), encoding="utf-8")
```

Et, en premier test du bloc principal :

```python
    if len(sys.argv) > 3 and sys.argv[1] == "modifier":
        modifier(int(sys.argv[2]), " ".join(sys.argv[3:]))
```
