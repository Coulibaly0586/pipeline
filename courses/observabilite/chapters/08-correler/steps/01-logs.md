---
title: Le trace_id dans les logs
points: 25
checks:
  - name: "Loki trouve des logs de Mémo avec un trace_id"
    run: |-
      curl -sG http://127.0.0.1:3100/loki/api/v1/query --data-urlencode 'query=sum(count_over_time({service="memo"} | json | trace_id != "" [7d]))' | python3 -c "import json, sys; r=json.load(sys.stdin)['data']['result']; print(int(float(r[0]['value'][1])) if r else 0)"
    expect:
      gt: 0
  - name: "Le trace_id d'un log mène à sa trace dans Tempo"
    run: |-
      id=$(curl -sG http://127.0.0.1:3100/loki/api/v1/query_range --data-urlencode 'query={service="memo"} | json | trace_id != ""' --data-urlencode 'limit=1' | python3 -c "import json, sys; r=json.load(sys.stdin)['data']['result']; print(json.loads(r[0]['values'][0][1])['trace_id'] if r else '')"); [ -n "$id" ] && curl -s -o /dev/null -w '%{http_code}' "http://127.0.0.1:3200/api/v2/traces/$id"
    expect:
      equals: "200"
hints:
  - "Mémo n'ajoute le trace_id que si les traces sont actives (chapitre 7)."
  - "LogQL : | json décode la ligne, puis on filtre sur le champ trace_id."
---

Depuis le chapitre 7, chaque ligne de log écrite pendant une requête porte l'identifiant de sa trace :

```bash
docker compose logs --tail 3 memo
```

Retrouve-les dans Loki, puis suis l'une d'elles jusqu'à sa trace :

```bash
curl -sG http://127.0.0.1:3100/loki/api/v1/query_range \
  --data-urlencode 'query={service="memo"} | json | trace_id != ""' --data-urlencode 'limit=1'
# Remplace <id> par un trace_id de la réponse :
curl -s http://127.0.0.1:3200/api/v2/traces/<id> | head -c 400
```

Dans Grafana, **Explore** → **Loki** : `{service="memo"} | json | trace_id != ""`. Pour l'instant, il faut copier l'identifiant à la main : l'étape suivante crée le lien.
