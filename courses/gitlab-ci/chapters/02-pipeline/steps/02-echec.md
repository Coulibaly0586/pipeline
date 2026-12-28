---
title: Un pipeline qui échoue
points: 40
checks:
  - name: "Un pipeline de main a échoué au lint, et ses tests ont été sautés"
    run: |-
      T=$(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-); for p in $(curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/pipelines?ref=main&status=failed" -H "PRIVATE-TOKEN: $T" | python3 -c "import json, sys; [print(p['id']) for p in json.load(sys.stdin)]"); do curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/pipelines/$p/jobs?include_retried=false" -H "PRIVATE-TOKEN: $T" | python3 -c "import json, sys; j={x['name']: x['status'] for x in json.load(sys.stdin)}; print('oui' if j.get('lint') == 'failed' and j.get('tests') == 'skipped' else '')"; done | grep -m1 oui
    expect:
      equals: "oui"
  - name: "echec.txt garde l'erreur du linter (F401)"
    run: |-
      grep -c "F401" echec.txt
    expect:
      gt: 0
  - name: "Le dernier pipeline de main a de nouveau réussi"
    run: |-
      curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/pipelines?ref=main&per_page=1" -H "PRIVATE-TOKEN: $(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-)" | python3 -c "import json, sys; print(json.load(sys.stdin)[0]['status'])"
    expect:
      equals: "success"
hints:
  - "F401 : un import qui ne sert pas. Ruff le signale, et le job lint échoue."
  - "Le journal d'un job : GET /projects/root%2Fmemo/jobs/<id>/trace"
---

Une erreur, exprès : un import inutile parmi ceux de `memo.py`.

```bash
cd ~/memo-gitlab/memo
sed -i 's/^import getpass$/import getpass\nimport os.path as inutile/' memo.py
git commit -am "Un import en trop"
git push
```

Attends la fin du pipeline (`pipelines` de l'étape précédente) : `lint` échoue, et `tests` est **sauté**. Lis le journal du job `lint` par l'API, et garde-le dans `echec.txt` :

```bash
cd ~/memo-gitlab
T=$(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-)
p=$(curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/pipelines?ref=main&per_page=1" -H "PRIVATE-TOKEN: $T" | python3 -c "import json, sys; print(json.load(sys.stdin)[0]['id'])")
j=$(curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/pipelines/$p/jobs" -H "PRIVATE-TOKEN: $T" | python3 -c "import json, sys; print([x['id'] for x in json.load(sys.stdin) if x['name'] == 'lint'][0])")
curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/jobs/$j/trace" -H "PRIVATE-TOKEN: $T" | tee echec.txt | tail -n 15
```

La correction : on retire la ligne, et le pipeline repasse au vert.

```bash
cd ~/memo-gitlab/memo
sed -i '/^import os.path as inutile$/d' memo.py
git commit -am "Retirer l'import en trop"
git push
```
