## Artefact ou cache ?

Chaque job démarre dans un conteneur neuf : rien ne passe d'un job à l'autre, sauf ce qu'on demande explicitement.

| | Artefact | Cache |
|---|---|---|
| pour | **transmettre** un résultat (un paquet, un rapport) | **accélérer** (des dépendances téléchargées) |
| garanti ? | oui : les jobs suivants le reçoivent | non : s'il manque, le job doit marcher quand même |
| stocké | dans GitLab, téléchargeable, avec une durée (`expire_in`) | près du runner |
| exemple | `dist/memo.tar.gz`, `rapport-tests.xml` | `.cache/pip` |

Ne mets **jamais** dans le cache ce dont un autre job a besoin pour être juste : c'est le rôle des artefacts.

## Les rapports

`artifacts: reports:` donne à GitLab des fichiers qu'il sait lire :

```yaml
artifacts:
  when: always               # même si les tests échouent : c'est là qu'on en a besoin
  reports:
    junit: rapport-tests.xml # le détail des tests, dans l'onglet Tests du pipeline et dans la merge request
```

D'autres rapports existent : couverture de code, analyse de sécurité, qualité de code.

## La clé du cache

```yaml
cache:
  key:
    files: [requirements-dev.txt]   # la clé change quand le fichier change
  paths: [.cache/pip]
```

Tant que les dépendances ne bougent pas, le cache est réutilisé ; dès que `requirements-dev.txt` change, on repart d'un cache neuf. Le journal le dit : `Successfully extracted cache`, ou `cache not found`.

## needs : sortir de l'ordre des étapes

Par défaut, un job attend la fin de **toute** l'étape précédente. Avec `needs`, il n'attend que les jobs qu'il cite :

```yaml
tests:
  stage: test
  needs: []                 # n'attend personne : démarre en même temps que le lint

paquet:
  stage: build
  needs: [tests]            # n'attend que les tests, et reçoit leurs artefacts
```

Le pipeline devient un **graphe** (DAG) : plus rapide, et on voit ce qui dépend de quoi.
