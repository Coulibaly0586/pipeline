## argparse, la CLI de la bibliothèque standard

Une ligne de commande correcte a une **aide** (`--help`), refuse proprement ce qu'elle ne comprend pas (code 2), et se découpe en **sous-commandes**, comme `git` ou `kubectl`. `argparse` fait tout ça, sans dépendance :

```python
import argparse

def construire_parseur() -> argparse.ArgumentParser:
    parseur = argparse.ArgumentParser(prog="memoctl", description="Exploiter Mémo")
    parseur.add_argument("--url", default=os.environ.get("MEMO_URL", "http://127.0.0.1:8098"))
    sous = parseur.add_subparsers(dest="commande")

    ajouter = sous.add_parser("ajouter", help="ajoute une note")
    ajouter.add_argument("texte")

    lister = sous.add_parser("lister", help="liste les notes")
    lister.add_argument("--limite", type=int, default=None)
    lister.add_argument("--json", action="store_true")
    return parseur
```

`type=int` convertit et vérifie : `--limite trois` est refusé avec un message clair et le code 2, sans une ligne de code de ta part.

## L'ordre de priorité de la configuration

La règle des bons outils (et de Docker, kubectl, Terraform…) : **l'option l'emporte sur la variable d'environnement, qui l'emporte sur la valeur par défaut**. `default=os.environ.get("MEMO_URL", "…")` l'applique en une ligne.

## main() renvoie le code de sortie

```python
def main(argv: list[str] | None = None) -> int:
    args = construire_parseur().parse_args(argv)
    if args.commande == "ajouter":
        return ajouter(args.url, args.texte)
    …
    return 0

if __name__ == "__main__":
    sys.exit(main())
```

Deux détails qui serviront au chapitre des tests : `main` accepte la liste des arguments (un test l'appelle avec `main(["lister", "--json"])`), et **renvoie** un code au lieu d'appeler `sys.exit` partout.

## Deux sorties : humaine et machine

Un humain veut une ligne lisible ; un script veut du **JSON**, stable et facile à lire avec `jq`. Une option `--json` offre les deux, sans parser du texte :

```bash
memoctl lister --limite 3
memoctl lister --json | jq length
```
