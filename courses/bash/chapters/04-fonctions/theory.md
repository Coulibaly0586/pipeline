## Des fonctions

```bash
saluer() {
  local nom="$1"          # local : la variable n'existe que dans la fonction
  echo "Bonjour $nom"
}

saluer "Inès"
```

Une fonction reçoit ses arguments comme un script (`$1`, `"$@"`, `$#`) et se termine par un code, comme une commande : `return 1` pour un échec. Sans `local`, une variable définie dans une fonction écrase celle du même nom dans tout le script : c'est la source de bugs la plus sournoise des longs scripts.

## Une bibliothèque commune

Quand plusieurs scripts ont besoin des mêmes fonctions (journaliser, s'arrêter proprement, connaître l'adresse de Mémo), on les range dans **un fichier commun**, que chaque script charge avec `source` :

```bash
# outils/lib.sh : rien n'est exécuté, on ne fait que définir des fonctions
journal() { … }
mourir()  { … }
```

```bash
# dans un script
source "$(dirname "$0")/lib.sh"
journal INFO "démarrage"
```

`source` (ou `.`) lit le fichier **dans le shell courant** : ses fonctions deviennent disponibles. Une bibliothèque ne doit donc **rien faire** quand on la charge : seulement définir.

## D'où charger la bibliothèque ?

`source lib.sh` cherche le fichier **dans le dossier courant** : le script marche depuis `~/memo-bash/outils`, et plus depuis ailleurs (une tâche planifiée tourne depuis `/` ou `~`). `$(dirname "$0")` donne le dossier **du script** : le chargement marche d'où qu'on le lance.

## Journaliser

Un bon journal se lit sans le script sous les yeux : **quand**, **quelle gravité**, **quoi**.

```text
2026-12-31T09:14:02 [INFO] sauvegarde de 12 notes
2026-12-31T09:14:02 [ERREUR] Mémo injoignable : http://127.0.0.1:8097
```

Il part sur la **sortie d'erreur** : la sortie standard reste aux données (un export, un rapport), que l'on peut rediriger dans un fichier sans y mélanger les messages.
