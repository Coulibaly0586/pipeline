# Banc d'essai des cours

Un cours DevOps vieillit vite : une image retirée d'un registre, une option qui change, et un chapitre ne fonctionne plus sans qu'aucune ligne du dépôt n'ait bougé. Le banc rejoue le parcours d'un élève pour le détecter.

## Ce qu'il vérifie

| Outil | Rôle |
|---|---|
| `images.py` | chaque image citée dans les cours existe encore (sans rien télécharger) |
| `run.py` | rejoue les scénarios de `plan.yaml`, puis exécute les vérifications des chapitres **comme la CLI** et les juge avec **le code du serveur** |

Le banc ne contient **aucune solution en dur** : `extract.py` copie les Dockerfiles, les fichiers Compose et les scripts depuis les étapes du cours, comme le ferait un élève. Si une étape est fausse, le banc échoue.

Le plan contient aussi des **contre-tests** (`expect: fail`) : une vérification qui accepterait une étape non faite est un bug.

## Lancer

Automatiquement : GitHub Actions (`.github/workflows/bench.yml`) à chaque modification d'un cours, et chaque lundi.

À la main, **uniquement sur une VM Linux jetable** avec Docker :

```bash
pip install -r backend/requirements.txt
BENCH_DISPOSABLE=1 python bench/run.py              # tout le parcours
BENCH_DISPOSABLE=1 python bench/run.py --only 32 33
python bench/images.py
```

> ⚠️ Le chapitre 30 rejoue `docker container prune`, `image prune` et `volume prune` : sur ta machine de travail, ils supprimeraient des conteneurs et des volumes sans rapport avec le banc. C'est pourquoi `run.py` refuse de démarrer hors CI sans `BENCH_DISPOSABLE=1`.

## Ajouter un chapitre

1. Un script `scenarios/<nom>.sh` qui prépare la machine avec les commandes du cours (il commence par `source "$(dirname "$0")/lib.sh"`).
2. S'il a besoin d'un fichier écrit par l'élève, l'extraire dans `extract.py`.
3. Une entrée dans `plan.yaml`, à sa place dans l'ordre du cours.
