---
title: Pousser le pipeline final
points: 30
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

Dans l'onglet Actions, les jobs de tests apparaissent sous la forme `tests (3.12) / unittest` : le workflow réutilisable tourne une fois par version de la matrice.

✔️ **Fin des chapitres.** Mémo a un pipeline complet : lint et tests sur deux versions, image construite, analysée puis publiée sur GHCR, actions épinglées et surveillées par Dependabot, releases protégées par une approbation, et des briques réutilisables. Reste le **projet final** : écrire seul le pipeline d'un nouveau service.
