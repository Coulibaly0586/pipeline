---
title: Un changement par merge request
points: 35
checks:
  - name: "Une merge request de root/stats a été fusionnée"
    run: |-
      curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fstats/merge_requests?state=merged" -H "PRIVATE-TOKEN: $(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-)" | python3 -c "import json, sys; print(len(json.load(sys.stdin)) > 0)"
    expect:
      equals: "True"
  - name: "Son pipeline n'a fait que vérifier : ni image, ni déploiement"
    run: |-
      T=$(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-); p=$(curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fstats/pipelines?source=merge_request_event&status=success&per_page=1" -H "PRIVATE-TOKEN: $T" | python3 -c "import json, sys; print(json.load(sys.stdin)[0]['id'])"); curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fstats/pipelines/$p/jobs" -H "PRIVATE-TOKEN: $T" | python3 -c "import json, sys; print(sorted(j['name'] for j in json.load(sys.stdin)))"
    expect:
      equals: "['verifier']"
  - name: "Après la fusion, la recette tourne le commit fusionné"
    run: |-
      T=$(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-); m=$(curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fstats/merge_requests?state=merged&per_page=1" -H "PRIVATE-TOKEN: $T" | python3 -c "import json, sys; d=json.load(sys.stdin)[0]; print((d.get('merge_commit_sha') or d['sha'])[:8])"); echo "$(docker inspect -f '{{.Config.Image}}' stats-recette) $m" | awk '{print ($1 == "localhost:5050/root/stats:" $2) ? "à jour" : $1 " au lieu de " $2}'
    expect:
      equals: "à jour"
  - name: "Aucun pipeline de branche en double"
    run: |-
      curl -s "http://127.0.0.1:8929/api/v4/projects/root%2Fstats/pipelines?source=push" -H "PRIVATE-TOKEN: $(grep '^GITLAB_TOKEN=' .env | cut -d= -f2-)" | python3 -c "import json, sys; print(sorted({p['ref'] for p in json.load(sys.stdin)}))"
    expect:
      equals: "['main']"
hints:
  - "Fusionne sans « squash » ni rebase : le commit de fusion devient la tête de main, et c'est lui que la recette doit faire tourner."
  - "La merge request doit être la dernière fusionnée de root/stats."
---

Fais passer une modification de `stats` (par exemple, la version affichée par défaut dans `memo.py`) par une **branche** et une **merge request** : son pipeline ne doit que vérifier. Fusionne-la ; le pipeline de `main` livre alors le commit fusionné en recette.

Une fois le projet validé, le corrigé s'affiche sous les étapes.
