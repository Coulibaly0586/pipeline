---
title: Le projet stats et son pipeline
points: 30
checks:
  - name: "Le projet root/stats existe, privé, avec memo.py et un Dockerfile sur main"
    run: |-
      T=$(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-); v=$(curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fstats" -H "PRIVATE-TOKEN: $T" | python3 -c "import json, sys; print(json.load(sys.stdin)['visibility'])"); f=$(curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fstats/repository/tree?ref=main" -H "PRIVATE-TOKEN: $T" | python3 -c "import json, sys; n={x['name'] for x in json.load(sys.stdin)}; print({'memo.py', 'Dockerfile'} <= n)"); echo "$v $f"
    expect:
      equals: "private True"
  - name: "Son pipeline inclut les modèles du projet root/memo"
    run: |-
      grep -cE '^ *- project: root/memo$|^ *file: ci/modeles.yml$' stats/.gitlab-ci.yml
    expect:
      equals: "2"
  - name: "Le dernier pipeline de main a réussi, avec le job verifier"
    run: |-
      T=$(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-); p=$(curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fstats/pipelines?ref=main&per_page=1" -H "PRIVATE-TOKEN: $T" | python3 -c "import json, sys; d=json.load(sys.stdin)[0]; print(d['id'] if d['status'] == 'success' else 0)"); curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fstats/pipelines/$p/jobs" -H "PRIVATE-TOKEN: $T" | python3 -c "import json, sys; print([j['status'] for j in json.load(sys.stdin) if j['name'] == 'verifier'])"
    expect:
      equals: "['success']"
hints:
  - "Le code de stats : projets/obs-memo du dépôt du cours, récupéré comme Mémo au chapitre 1."
  - "include: project lit le fichier sur la branche par défaut de root/memo."
---

Crée le projet `root/stats`, pousse-y le code, et écris son `.gitlab-ci.yml` (voir le tableau des exigences dans la théorie). À cette étape, le pipeline de `main` doit au moins vérifier le code avec le job `verifier`.

Les vérifications regardent le projet par l'API, ton fichier `stats/.gitlab-ci.yml`, et le dernier pipeline de `main`.
