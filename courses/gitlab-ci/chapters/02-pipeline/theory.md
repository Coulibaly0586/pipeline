## Le fichier .gitlab-ci.yml

```yaml
stages: [lint, test]          # les étapes, dans l'ordre

lint:                         # un job : son nom est libre
  stage: lint                 # à quelle étape il appartient
  image: python:3.13-slim     # le conteneur dans lequel il tourne
  script:                     # les commandes, une par ligne ; la première qui échoue arrête le job
    - pip install -r requirements-dev.txt
    - ruff check .

tests:
  stage: test
  image: python:3.13-slim
  script:
    - python -m unittest discover -s tests -v
```

- Les jobs d'une **même étape** tournent en parallèle (si des runners sont libres).
- Une étape ne commence que si **tous** les jobs de l'étape précédente ont réussi. Sinon, les jobs suivants sont **sautés** (*skipped*) : pas la peine de tester un code qui ne passe pas le linter.
- Chaque job commence par **cloner** le dépôt, au commit du pipeline, dans un conteneur neuf.

## Le cycle de vie d'un pipeline

```
push ──► created ──► pending (attend un runner) ──► running ──► success
                                                          └──► failed  (un job a échoué)
```

| État d'un job | Sens |
|---|---|
| `pending` | il attend qu'un runner le prenne |
| `running` | un runner l'exécute |
| `success` / `failed` | terminé |
| `skipped` | pas lancé : une étape précédente a échoué |
| `manual` | il attend un clic (chapitre 4) |

## Suivre par l'API

Tout ce que montre l'interface se lit aussi par l'API, avec le jeton :

```
GET /api/v4/projects/root%2Fmemo/pipelines?ref=main          les pipelines de main
GET /api/v4/projects/root%2Fmemo/pipelines/<id>/jobs         les jobs d'un pipeline
GET /api/v4/projects/root%2Fmemo/jobs/<id>/trace             le journal d'un job
```

`root%2Fmemo` : le chemin du projet, avec le `/` encodé.
