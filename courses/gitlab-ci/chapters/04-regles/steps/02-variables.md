---
title: Une variable protégée, puis la fusion
points: 40
checks:
  - name: "NOTIF_JETON est une variable masquée et protégée"
    run: |-
      curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/variables/NOTIF_JETON" -H "PRIVATE-TOKEN: $(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-)" | python3 -c "import json, sys; d=json.load(sys.stdin); print(d['masked'], d['protected'])"
    expect:
      equals: "True True"
  - name: "La merge request est fusionnée"
    run: |-
      curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/merge_requests?source_branch=regles" -H "PRIVATE-TOKEN: $(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-)" | python3 -c "import json, sys; print(json.load(sys.stdin)[0]['state'])"
    expect:
      equals: "merged"
  - name: "Sur main, le job annoncer a reçu le jeton, masqué dans son journal"
    run: |-
      T=$(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-); j=$(curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/jobs?scope=success&per_page=50" -H "PRIVATE-TOKEN: $T" | python3 -c "import json, sys; print([x['id'] for x in json.load(sys.stdin) if x['name'] == 'annoncer' and x['ref'] == 'main'][0])"); v=$(curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/variables/NOTIF_JETON" -H "PRIVATE-TOKEN: $T" | python3 -c "import json, sys; print(json.load(sys.stdin)['value'])"); trace=$(curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/jobs/$j/trace" -H "PRIVATE-TOKEN: $T"); echo "$(echo "$trace" | grep -c '\[MASKED\]') $(echo "$trace" | grep -c "$v")" | awk '{print ($1 > 0 && $2 == 0) ? "masqué" : "visible ou absent"}'
    expect:
      equals: "masqué"
hints:
  - "Une valeur masquée doit faire au moins 8 caractères, sans espace."
  - "La fusion échoue tant que GitLab vérifie la merge request : attends quelques secondes et recommence."
---

Le secret, rangé dans les variables du projet, **masqué** et **protégé** (dans l'interface : **Settings → CI/CD → Variables**) :

```bash
cd ~/memo-gitlab
curl -s -X POST "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/variables" -H "PRIVATE-TOKEN: $(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-)" \
  --data "key=NOTIF_JETON&value=$(openssl rand -hex 16)&masked=true&protected=true" \
  | python3 -c "import json, sys; d=json.load(sys.stdin); print(d['key'], 'masquée' if d['masked'] else '', 'protégée' if d['protected'] else '')"
```

Un job qui s'en sert, sur `main` seulement. Ajoute à la fin de `memo/.gitlab-ci.yml` (toujours sur la branche `regles`) :

```yaml
annoncer:
  stage: build
  needs: [paquet]
  rules:
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH
  script:
    - test -n "$NOTIF_JETON" || { echo "NOTIF_JETON est vide"; exit 1; }
    - echo "Annonce du paquet $CI_COMMIT_SHORT_SHA, avec le jeton $NOTIF_JETON"
```

```bash
cd ~/memo-gitlab/memo
git commit -am "CI : annoncer le paquet (variable protégée)"
git push
```

Le pipeline de la merge request repart, toujours sans `annoncer`. Fusionne (bouton **Merge**, ou l'API), puis récupère `main` :

```bash
cd ~/memo-gitlab
until curl -s -X PUT "http://127.0.0.1:8929/api/v4/projects/root%2Fmemo/merge_requests/1/merge" -H "PRIVATE-TOKEN: $(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-)" \
  | python3 -c "import json, sys; sys.exit(json.load(sys.stdin).get('state') != 'merged')"; do sleep 5; done
cd memo && git switch main && git pull && git branch -d regles
```

Le pipeline de `main` contient tout : `lint`, `tests`, `paquet`, `verifier`, `annoncer`. Dans le journal d'`annoncer`, le jeton apparaît comme `[MASKED]`.
