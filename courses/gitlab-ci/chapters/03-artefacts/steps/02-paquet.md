---
title: Un paquet transmis d'un job à l'autre
points: 40
checks:
  - name: "Le paquet de main se télécharge depuis GitLab, et contient memo.py"
    run: |-
      curl -s -o /tmp/paquet.zip "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/jobs/artifacts/main/download?job=paquet" -H "PRIVATE-TOKEN: $(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-)" && python3 -c "import io, tarfile, zipfile; z=zipfile.ZipFile('/tmp/paquet.zip'); n=[x for x in z.namelist() if x.endswith('.tar.gz')][0]; print('memo.py' in tarfile.open(fileobj=io.BytesIO(z.read(n))).getnames())"
    expect:
      equals: "True"
  - name: "Le job verifier a reçu le paquet du job paquet"
    run: |-
      T=$(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-); j=$(curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/jobs?scope=success&per_page=50" -H "PRIVATE-TOKEN: $T" | python3 -c "import json, sys; print([x['id'] for x in json.load(sys.stdin) if x['name'] == 'verifier'][0])"); curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/jobs/$j/trace" -H "PRIVATE-TOKEN: $T" | grep -c "memo.py"
    expect:
      gt: 0
  - name: "Les tests n'attendent pas le lint (needs: []), le paquet n'attend que les tests"
    run: |-
      awk '/^[a-z]/ {job = $1} /^  needs:/ {sub(/^  needs: */, ""); print job, $0}' memo/.gitlab-ci.yml | grep -cE '^(tests: \[\]|paquet: \[tests\])$'
    expect:
      equals: "2"
hints:
  - "artifacts: paths: [dist/] dans le job paquet ; le job verifier les reçoit grâce à needs: [paquet]."
  - "Le téléchargement de la dernière archive d'un job : GET /projects/root%2Fmemo/jobs/artifacts/main/download?job=paquet"
---

Une étape `build` : le job `paquet` fabrique une archive de Mémo et la publie en **artefact** ; le job `verifier` la reçoit et regarde son contenu. Et les tests n'attendent plus le lint.

Dans `memo/.gitlab-ci.yml`, remplace la première ligne par :

```yaml
stages: [lint, test, build]
```

ajoute `needs: []` au job `tests` (sous `stage: test`) :

```yaml
  needs: []
```

et, à la fin du fichier :

```yaml
paquet:
  stage: build
  needs: [tests]
  script:
    - mkdir -p dist
    - tar czf "dist/memo-$CI_COMMIT_SHORT_SHA.tar.gz" memo.py Dockerfile README.md
  artifacts:
    paths: [dist/]
    expire_in: 1 week

verifier:
  stage: build
  needs: [paquet]
  script:
    - ls -l dist/
    - tar tzf dist/memo-*.tar.gz
```

```bash
cd ~/memo-gitlab/memo
git commit -am "CI : un paquet en artefact, et les tests sans attendre le lint"
git push
```

Dans le pipeline, l'onglet **Needs** montre le graphe : `lint` et `tests` partent ensemble ; `paquet` attend `tests` ; `verifier` attend `paquet`. Sur la page du job `paquet`, le bouton **Download** donne l'archive.

`$CI_COMMIT_SHORT_SHA` est une **variable prédéfinie** : GitLab en fournit des dizaines à chaque job (`CI_COMMIT_BRANCH`, `CI_PIPELINE_SOURCE`, `CI_PROJECT_DIR`…).
