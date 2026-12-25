---
title: Pousser et observer les jobs en parallèle
points: 30
checks:
  - name: "Le pipeline a réussi sur GitHub pour ton dernier commit"
    run: |-
      gh run list --workflow ci.yml --commit "$(git rev-parse HEAD)" --limit 1 --json conclusion -q '.[0].conclusion // "aucun pipeline"'
    expect:
      equals: "success"
  - name: "Le pipeline compte au moins trois jobs (lint + deux versions de Python)"
    run: |-
      gh run view $(gh run list --workflow ci.yml --commit "$(git rev-parse HEAD)" --limit 1 --json databaseId -q '.[0].databaseId') --json jobs -q '.jobs | length'
    expect:
      gt: 2
hints:
  - "Le pipeline met une à deux minutes : gh run watch le suit en direct, puis relance la vérification."
  - "« aucun pipeline » : ton dernier commit n'est pas encore poussé (git push)."
---

```bash
cd ~/memo-ci
git push
gh run watch
gh run view --log-failed      # en cas d'échec : seulement les étapes en erreur
```

Dans l'onglet Actions, les trois jobs démarrent ensemble. Pousse deux commits coup sur coup : le premier pipeline est annulé par `concurrency`. Au deuxième passage, l'étape *setup-python* affiche « Cache restored » : l'installation de Ruff est quasi instantanée.
