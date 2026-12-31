## Un outil qu'on peut confier

L'équipe veut utiliser memoctl comme n'importe quel outil : l'installer en une commande, le lancer par son nom, et avoir confiance quand quelqu'un le modifie. Trois choses en font un outil **livrable** :

| Quoi | Avec |
|---|---|
| s'installer, avoir une commande | `pyproject.toml`, `pip install` |
| ne pas régresser | des tests, avec `pytest` |
| rester lisible | un linter, `ruff` |

## pyproject.toml

Le fichier standard qui décrit un projet Python : son nom, sa version, ses dépendances, et les **commandes** qu'il installe.

```toml
[build-system]
requires = ["setuptools>=68"]
build-backend = "setuptools.build_meta"

[project]
name = "memoctl"
version = "1.0.0"
requires-python = ">=3.10"
dependencies = ["requests==2.32.3", "PyYAML==6.0.2"]

[project.scripts]
memoctl = "memoctl:main"          # la commande memoctl appelle la fonction main du module memoctl

[tool.setuptools]
py-modules = ["memoctl"]
```

```bash
.venv/bin/pip install -e .        # -e : « éditable », les modifications du code sont prises en compte aussitôt
.venv/bin/memoctl etat
```

## Tester sans le vrai Mémo

Un test qui dépend d'un serveur qui tourne est lent et fragile. On **remplace** les appels réseau par une fausse réponse, avec `monkeypatch` :

```python
import memoctl

class FausseReponse:
    def __init__(self, donnees, code=200):
        self.donnees, self.status_code = donnees, code
    def json(self):
        return self.donnees
    def raise_for_status(self):
        pass

def test_etat_affiche_le_nombre_de_notes(monkeypatch, capsys):
    reponses = {"/sante": {"statut": "ok"}, "/notes": [{"texte": "a"}, {"texte": "b"}]}
    monkeypatch.setattr(memoctl.requests, "request",
                        lambda methode, url, **options: FausseReponse(reponses[url.split("8098")[1]]))
    assert memoctl.main(["--url", "http://test:8098", "etat"]) == 0
    assert capsys.readouterr().out.strip() == "Mémo : ok, 2 notes"
```

C'est là que paient les choix des chapitres précédents : un `main(argv)` qui **renvoie** son code, et une seule fonction qui fait les requêtes (facile à remplacer).

## ruff

`ruff check .` repère en une fraction de seconde les imports inutilisés, les variables jamais lues, les comparaisons douteuses. Comme ShellCheck pour bash : un outil qui part en production n'a rien à signaler.
