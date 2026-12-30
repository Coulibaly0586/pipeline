## Les arguments

Ce qu'on tape après le nom du script lui arrive dans des variables spéciales :

| Variable | Contenu |
|---|---|
| `$1`, `$2`… | le premier, le deuxième argument |
| `$#` | le nombre d'arguments |
| `"$@"` | tous les arguments, chacun intact (même avec des espaces) |
| `$0` | le chemin du script lui-même |

```bash
./ajouter.sh "Réunion jeudi 10 h"     # $1 vaut « Réunion jeudi 10 h » : UN argument, grâce aux guillemets
```

## Le mode d'emploi

Un script appelé sans ce qu'il attend ne doit pas faire n'importe quoi : il explique comment l'utiliser, et s'arrête.

```bash
if [ "$#" -ne 1 ]; then
  echo "usage : $0 \"texte de la note\"" >&2
  exit 2
fi
```

`>&2` envoie le message sur la **sortie d'erreur** (stderr) : un script qui lit la sortie du tien ne récupère que les vraies données, et les erreurs restent visibles à l'écran.

## Les codes de sortie

Chaque commande se termine par un **code** : `0` veut dire « réussi », tout le reste « échoué ». `$?` donne le code de la dernière commande.

| Code | Convention |
|---|---|
| `0` | réussi |
| `1` | échec |
| `2` | mauvaise utilisation (arguments) |

Les codes permettent d'enchaîner sans `if` :

```bash
curl -sf "$url/sante" > /dev/null && echo "Mémo répond"
curl -sf "$url/sante" > /dev/null || { echo "Mémo injoignable" >&2; exit 1; }
```

`curl -f` est important : sans lui, curl réussit (code 0) même quand le serveur répond une erreur 500.

## Les valeurs par défaut

`${VAR:-défaut}` vaut `$VAR` si elle est définie et non vide, sinon `défaut`. C'est la façon simple de rendre un script configurable par l'environnement :

```bash
url="${MEMO_URL:-http://127.0.0.1:8097}"
```

```bash
./verifier.sh                                      # le Mémo local
MEMO_URL=https://memo.example.org ./verifier.sh    # un autre, sans toucher au script
```
