---
title: Des règles, et une merge request
points: 40
checks:
  - name: "La merge request de la branche regles existe"
    run: |-
      curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/merge_requests?source_branch=regles" -H "PRIVATE-TOKEN: $(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-)" | python3 -c "import json, sys; print(len(json.load(sys.stdin)) > 0)"
    expect:
      equals: "True"
  - name: "Son pipeline (merge_request_event) a réussi, avec seulement les vérifications"
    run: |-
      T=$(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-); p=$(curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/pipelines?source=merge_request_event&status=success&per_page=1" -H "PRIVATE-TOKEN: $T" | python3 -c "import json, sys; print(json.load(sys.stdin)[0]['id'])"); curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/pipelines/$p/jobs" -H "PRIVATE-TOKEN: $T" | python3 -c "import json, sys; print(sorted(j['name'] for j in json.load(sys.stdin)))"
    expect:
      equals: "['lint', 'tests']"
  - name: "Aucun pipeline de branche en double pour regles"
    run: |-
      curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/pipelines?ref=regles&source=push" -H "PRIVATE-TOKEN: $(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-)" | python3 -c "import json, sys; print(len(json.load(sys.stdin)))"
    expect:
      equals: "0"
hints:
  - "Sans merge request, la branche ne déclenche aucun pipeline : c'est le workflow qui le veut."
  - "verifier dépend de paquet (needs) : si paquet n'est que sur main, verifier doit avoir la même règle."
---

Les changements se font maintenant **par merge request**. Une branche `regles` :

```bash
cd ~/memo-gitlab/memo
git switch -c regles
```

Dans `memo/.gitlab-ci.yml`, ajoute le bloc `workflow`, juste après la ligne `stages:` :

```yaml
workflow:
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
    - if: $CI_COMMIT_BRANCH && $CI_OPEN_MERGE_REQUESTS
      when: never
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH
    - if: $CI_COMMIT_TAG
```

Et une règle aux jobs `paquet` et `verifier`, sous leur ligne `stage: build` : ils ne tournent que sur `main`.

```yaml
  rules:
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH
```

```bash
cd ~/memo-gitlab/memo
git commit -am "CI : pipelines de merge request, paquet seulement sur main"
git push -u origin regles
```

Aucun pipeline ne démarre : la branche n'a pas encore de merge request. Ouvre-la (dans l'interface, ou par l'API) :

```bash
cd ~/memo-gitlab
curl -s -X POST "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/merge_requests" -H "PRIVATE-TOKEN: $(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-)" \
  --data "source_branch=regles&target_branch=main&title=Pipelines de merge request" \
  | python3 -c "import json, sys; d=json.load(sys.stdin); print(d['web_url'])"
```

Le pipeline de la merge request ne contient que `lint` et `tests` : rien n'est fabriqué tant que le code n'est pas fusionné.
