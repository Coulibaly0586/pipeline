---
title: Pousser et voir la barrière Trivy
points: 20
checks:
  - name: "Le pipeline a réussi sur GitHub pour ton dernier commit"
    run: |-
      gh run list --workflow ci.yml --commit "$(git rev-parse HEAD)" --limit 1 --json conclusion -q '.[0].conclusion // "aucun pipeline"'
    expect:
      equals: "success"
hints:
  - "Le pipeline met une à deux minutes : gh run watch le suit en direct, puis relance la vérification."
  - "« aucun pipeline » : ton dernier commit n'est pas encore poussé (git push)."
---

```bash
cd ~/memo-ci
git push
gh run watch
```

Dans le job **image**, l'étape *Analyser l'image (Trivy)* affiche le tableau des failles : aucune critique corrigeable, la publication suit. Quelques jours plus tard, l'onglet *Pull requests* accueillera les premières propositions de Dependabot.
