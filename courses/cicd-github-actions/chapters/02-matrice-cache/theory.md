## La matrice

Une **matrice** lance le même job pour chaque combinaison de valeurs : versions de Python, systèmes d'exploitation…

```yaml
strategy:
  fail-fast: false          # si 3.12 échoue, on veut quand même le résultat de 3.13
  matrix:
    python-version: ["3.12", "3.13"]
```

`${{ matrix.python-version }}` reprend la valeur dans les steps. Deux versions × un job = deux jobs, en parallèle.

> ⚠️ Mets les versions **entre guillemets** : `3.10` sans guillemets est lu comme le nombre `3.1` par YAML.

## Plusieurs jobs, en parallèle

`lint` et `tests` ne dépendent pas l'un de l'autre : ils tournent **en même temps**, et le pipeline dure aussi longtemps que le plus lent. Pour imposer un ordre : `needs: [lint, tests]` (chapitre 3).

## Le cache

Chaque runner part de zéro : réinstaller les dépendances à chaque fois coûte du temps. `actions/setup-python` sait mettre en **cache** le dossier de pip, avec une clé calculée sur le fichier de dépendances :

```yaml
- uses: actions/setup-python@v7
  with:
    cache: pip
    cache-dependency-path: requirements-dev.txt   # la clé change quand ce fichier change
```

## concurrency

Tu pousses trois commits en une minute ? Seul le dernier pipeline compte. `concurrency` avec `cancel-in-progress: true` annule les précédents sur la même branche : moins d'attente, moins de minutes consommées.
