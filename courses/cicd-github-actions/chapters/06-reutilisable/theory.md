## Le copier-coller ne passe pas à l'échelle

Le workflow répète les mêmes étapes (installer Python, ses outils) dans plusieurs jobs, et chaque nouveau dépôt de l'équipe recopie tout. GitHub Actions offre deux façons de factoriser :

| | Action composite | Workflow réutilisable |
|---|---|---|
| Fichier | `.github/actions/<nom>/action.yml` | `.github/workflows/<nom>.yml` avec `on: workflow_call` |
| S'utilise | comme un **step** : `uses: ./.github/actions/preparer-python` | comme un **job** : `uses: ./.github/workflows/tests.yml` |
| Contient | des steps | des jobs complets (runners, permissions, matrice…) |
| Idéal pour | une suite d'étapes répétée | un pipeline type partagé par plusieurs dépôts |

## Entrées et paramètres

Les deux déclarent leurs **entrées** (`inputs:`), qu'on passe avec `with:`. Dans une action composite, chaque `run:` doit préciser `shell: bash`.

## Partager entre dépôts

Un workflow réutilisable d'un autre dépôt s'appelle avec son chemin complet, épinglé comme une action :

```yaml
uses: mon-equipe/workflows/.github/workflows/tests-python.yml@<sha>
```

C'est ainsi que les équipes plateforme fournissent un pipeline standard à des dizaines de dépôts : une correction profite à tous.
