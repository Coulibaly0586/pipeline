---
title: Récupérer Mémo et lancer ses tests
points: 25
checks:
  - name: "Les tests de Mémo passent sur ta machine"
    run: |-
      python3 -m unittest discover -s tests
  - name: "Le projet contient le code, les tests, le Dockerfile et la configuration du linter"
    run: |-
      for f in memo.py tests/test_memo.py Dockerfile pyproject.toml requirements-dev.txt; do test -f "$f" || exit 1; done
  - name: "C'est un dépôt Git sur la branche main"
    run: |-
      git branch --show-current
    expect:
      equals: "main"
hints:
  - "python3 -m unittest discover -s tests cherche les fichiers test_*.py dans tests/."
---

Mémo, l'API de notes du cours Linux, arrive cette fois avec ses **tests** et son **Dockerfile** :

```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/Coulibaly0586/pipeline.git /tmp/pipeline
git -C /tmp/pipeline sparse-checkout set projets/cicd-memo
cp -r /tmp/pipeline/projets/cicd-memo ~/memo-ci && rm -rf /tmp/pipeline
cd ~/memo-ci
python3 -m unittest discover -s tests -v
git init -b main
git add . && git commit -m "Mémo : code, tests et Dockerfile"
```

Lis `tests/test_memo.py` : un vrai serveur démarre sur un port libre, et chaque test l'interroge en HTTP.
