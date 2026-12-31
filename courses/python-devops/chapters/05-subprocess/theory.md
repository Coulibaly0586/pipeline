## Lancer une commande

Python sait déjà beaucoup faire (copier, archiver avec `shutil`, lire du JSON), mais un outil d'exploitation finit toujours par lancer une commande du système : `tar`, `pg_dump`, `kubectl`, `git`. Avec `subprocess.run` :

```python
import subprocess

resultat = subprocess.run(
    ["tar", "-czf", str(archive), "-C", str(parent), nom],   # une LISTE : un élément par argument
    check=True,              # un code de sortie non nul lève CalledProcessError
    capture_output=True,     # la sortie et les erreurs sont récupérées, pas affichées
    text=True,
)
```

## L'injection de commande

La tentation : une chaîne et `shell=True`.

```python
subprocess.run(f"tar -czf {dossier}/memo.tar.gz data", shell=True)     # ⚠️ DANGER
```

Si `dossier` vient d'un argument ou d'un fichier, et vaut `x; rm -rf ~`, le shell exécute **deux** commandes : l'archive, puis la suppression. C'est une **injection de commande**, l'une des failles les plus classiques des outils d'administration.

Avec une **liste** et sans shell, chaque élément est passé tel quel au programme : `x; rm -rf ~` devient un nom de dossier (bizarre, mais inoffensif). La règle : **toujours une liste, jamais `shell=True`** avec une donnée qui vient de l'extérieur.

## Quand la commande échoue

`check=True` transforme un code de sortie non nul en exception `subprocess.CalledProcessError`, qui contient le code et la sortie d'erreur de la commande (`erreur.stderr`). On l'attrape dans `main()`, comme les erreurs réseau : un message clair, le code 1.

## Ranger des fichiers

```python
from datetime import datetime
from pathlib import Path

dossier = Path(args.dossier)
dossier.mkdir(parents=True, exist_ok=True)
archive = dossier / f"memo-{datetime.now():%Y%m%d-%H%M%S}.tar.gz"

# Rotation : du plus récent au plus ancien, on supprime au-delà des N à garder
archives = sorted(dossier.glob("memo-*.tar.gz"), key=lambda p: p.stat().st_mtime, reverse=True)
for ancienne in archives[garder:]:
    ancienne.unlink()
```
