---
title: Pousser et récupérer l'image publiée
points: 35
checks:
  - name: "Le pipeline a réussi sur GitHub pour ton dernier commit"
    run: |-
      gh run list --workflow ci.yml --commit "$(git rev-parse HEAD)" --limit 1 --json conclusion -q '.[0].conclusion // "aucun pipeline"'
    expect:
      equals: "success"
  - name: "Le job image a réussi"
    run: |-
      gh run view $(gh run list --workflow ci.yml --commit "$(git rev-parse HEAD)" --limit 1 --json databaseId -q '.[0].databaseId') --json jobs -q '.jobs[] | select(.name == "image") | .conclusion'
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

L'image apparaît dans l'onglet **Packages** de ton profil GitHub. Elle est privée par défaut : rends-la publique (*Package settings → Change visibility*), puis lance-la n'importe où :

```bash
proprio=$(gh api user -q .login | tr '[:upper:]' '[:lower:]')
docker run -d --name memo -p 8080:8080 "ghcr.io/$proprio/memo-ci:main"
curl -s http://127.0.0.1:8080/sante; echo
docker rm -f memo
```

Les noms d'images doivent être en minuscules : `metadata-action` s'en charge dans le pipeline, `tr` ici.
