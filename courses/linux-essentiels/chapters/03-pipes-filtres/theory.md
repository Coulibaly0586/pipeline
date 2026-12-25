## La philosophie Unix

Chaque outil fait **une seule chose, bien**, et lit du texte sur son **entrée standard** pour écrire du texte sur sa **sortie standard**. Le **pipe** `|` branche la sortie de l'un sur l'entrée du suivant :

```bash
awk '{print $1}' access.log | sort | uniq -c | sort -rn | head -5
#  les IP          trier  compter    par nombre      les 5 premières
```

## Les trois flux

| Flux | Numéro | Redirection |
|---|---|---|
| entrée standard (stdin) | 0 | `< fichier` |
| sortie standard (stdout) | 1 | `> fichier` (écrase), `>> fichier` (ajoute) |
| sortie d'erreur (stderr) | 2 | `2> erreurs.log`, `2>&1` (vers la sortie standard) |

`commande > /dev/null 2>&1` : on jette tout, sortie et erreurs.

## La boîte à outils

| Outil | Rôle | Exemple |
|---|---|---|
| `grep` | garder les lignes qui correspondent | `grep -E '" 5[0-9]{2} ' access.log` |
| `awk` | découper en colonnes, calculer | `awk '$9 == 404 {print $7}'` |
| `sort` | trier (`-n` numérique, `-r` inversé) | `sort -rn` |
| `uniq -c` | compter les lignes **consécutives** identiques | toujours après `sort` |
| `head` / `tail` | début / fin (`tail -f` : suivre en direct) | `head -5` |
| `wc -l` | compter les lignes | `grep -c` fait pareil pour grep |
| `sed` | rechercher-remplacer | `sed -E 's/a/b/'` |
| `cut`, `tr` | colonnes simples, remplacement de caractères | `cut -d: -f1 /etc/passwd` |

## Lire un journal nginx

```
203.0.113.8 - - [25/Dec/2026:10:00:01 +0100] "GET /notes HTTP/1.1" 200 512 "-" "curl/8.5"
$1 (client)        $4 (date)                $6 $7 (méthode, chemin)  $9 (statut) $10 (octets)
```

> 💡 `uniq` ne compte que les lignes **qui se suivent** : sans `sort` avant, le résultat est faux.
