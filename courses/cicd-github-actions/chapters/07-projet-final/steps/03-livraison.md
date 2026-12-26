---
title: La livraison
points: 30
checks:
  - name: "Le job image attend lint et test"
    run: |-
      python3 -c "import yaml,os; n=yaml.safe_load(open(os.path.expanduser('~/memo-obs-ci/.github/workflows/ci.yml')))['jobs'].get('image', {}).get('needs', []); print(sorted([n] if isinstance(n, str) else n))"
    expect:
      equals: "['lint', 'test']"
  - name: "L'image va sur GHCR, avec des tags calculés (metadata-action)"
    run: |-
      grep -c -e 'ghcr.io' -e 'docker/metadata-action@' -e 'docker/build-push-action@' ~/memo-obs-ci/.github/workflows/ci.yml
    expect:
      gt: 2
  - name: "Rien n'est publié depuis une pull request"
    run: |-
      grep -c "push: \${{ github.event_name != 'pull_request' }}" ~/memo-obs-ci/.github/workflows/ci.yml
    expect:
      equals: "1"
  - name: "Le pipeline est commité dans le dépôt"
    run: |-
      cd ~/memo-obs-ci && git ls-files .github/workflows/ci.yml .github/dependabot.yml | wc -l && git status --porcelain .github | wc -l
    expect:
      equals: "2\n0"
hints:
  - "needs: [lint, test] sur le job image (chapitre 3)."
  - "metadata-action fabrique les tags (branche, version sémantique des tags v*) à passer à build-push-action (chapitre 5)."
---

**Ce qui est attendu :**

- un job **`image`** qui ne démarre qu'après `lint` et `test` ;
- une image construite et poussée sur **GHCR**, avec des tags calculés par `docker/metadata-action` (la branche, et la version pour un tag `v1.2.3`) ;
- **aucune publication** depuis une pull request : l'image est construite et scannée, mais pas poussée ;
- le pipeline et Dependabot **commités** dans le dépôt.

Pour aller jusqu'au bout : pousse le dépôt sur GitHub, regarde le pipeline passer, puis crée le tag `v1.0.0` et vérifie l'image publiée dans les packages du dépôt.

✔️ **Projet terminé.** Un service livré sans pipeline en a maintenant un, vérifié, sûr et automatique, écrit seul à partir des règles de l'équipe : c'est le cœur du métier DevOps. Prochaine étape : le [cours DevSecOps](/cours/devsecops).
