## Le mode strict

Par défaut, bash **continue** après une erreur. Un `cd` raté suivi d'un `rm -rf *`, et c'est le mauvais dossier qui est vidé. Trois options changent ça :

```bash
set -euo pipefail
```

| Option | Effet |
|---|---|
| `-e` | le script s'arrête dès qu'une commande échoue |
| `-u` | une variable jamais définie est une erreur (une faute de frappe ne vaut plus « vide ») |
| `-o pipefail` | un pipe échoue si **une** de ses commandes échoue, pas seulement la dernière |

> ⚠️ `-e` ne s'applique pas aux commandes testées (`if commande`, `commande || …`) : c'est voulu, c'est comme ça qu'on gère une erreur attendue.

## Nettoyer quoi qu'il arrive

Un script qui crée des fichiers temporaires doit les supprimer, **même s'il s'arrête en erreur**. `trap` enregistre une commande à lancer à la sortie du script, quelle qu'elle soit :

```bash
tmp=$(mktemp -d)                 # un dossier temporaire au nom unique, privé
trap 'rm -rf "$tmp"' EXIT        # supprimé à la fin, en succès comme en échec
```

`mktemp` crée un nom imprévisible (pas de collision entre deux exécutions, pas de piège tendu par un autre utilisateur), dans `$TMPDIR` ou `/tmp`.

## Écrire d'un seul coup

Un script interrompu au milieu d'une écriture laisse un fichier **à moitié écrit**, qui a l'air valide. La parade : tout préparer dans le dossier temporaire, **vérifier**, puis déplacer le résultat à sa place avec `mv`. Sur un même système de fichiers, `mv` est **atomique** : le fichier final est complet, ou absent.

```bash
curl -sf "$url/notes" > "$tmp/notes.json"
python3 -m json.tool "$tmp/notes.json" > /dev/null      # c'est bien du JSON
mv "$tmp/notes.json" "sauvegardes/notes-$(date +%Y%m%d-%H%M%S).json"
```

## Une seule exécution à la fois

Une sauvegarde planifiée toutes les 5 minutes qui en dure 6, et deux copies tournent en même temps. `flock` pose un **verrou** sur un fichier :

```bash
exec 9> /tmp/memo-sauvegarde.lock         # le descripteur 9 ouvre le fichier du verrou
flock -n 9 || mourir "une sauvegarde est déjà en cours"
```

`-n` : si le verrou est déjà pris, on n'attend pas, on abandonne. Le verrou est rendu automatiquement à la fin du script, même s'il plante.
