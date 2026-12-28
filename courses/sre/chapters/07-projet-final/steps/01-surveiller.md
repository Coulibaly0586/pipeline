---
title: stats sous surveillance
points: 30
checks:
  - name: "Prometheus lit les métriques de stats (job stats), version stats-1.0"
    run: |-
      curl -sG http://127.0.0.1:9090/api/v1/query --data-urlencode 'query=memo_build_info{job="stats"}' | python3 -c "import json, sys; r=json.load(sys.stdin)['data']['result']; print(r[0]['metric']['version'] if r else 'absent')"
    expect:
      equals: "stats-1.0"
  - name: "StatsInjoignable et StatsErreurs : critiques, de l'équipe stats, avec résumé, description et fiche"
    run: |-
      curl -s http://127.0.0.1:9090/api/v1/rules | python3 -c "import json, sys; r={x['name']: x for g in json.load(sys.stdin)['data']['groups'] for x in g['rules'] if x['type'] == 'alerting'}; print(all(n in r and r[n]['labels'].get('severity') == 'critique' and r[n]['labels'].get('equipe') == 'stats' and {'summary', 'description', 'runbook_url'} <= set(r[n]['annotations']) for n in ('StatsInjoignable', 'StatsErreurs')))"
    expect:
      equals: "True"
  - name: "Leurs règles ne regardent que le job stats"
    run: |-
      curl -s http://127.0.0.1:9090/api/v1/rules | python3 -c "import json, sys; r={x['name']: x['query'] for g in json.load(sys.stdin)['data']['groups'] for x in g['rules'] if x['type'] == 'alerting'}; print(all('job=\"stats\"' in r.get(n, '') for n in ('StatsInjoignable', 'StatsErreurs')))"
    expect:
      equals: "True"
  - name: "Leurs fiches existent, avec les cinq sections"
    run: |-
      for f in runbooks/stats-injoignable.md runbooks/stats-erreurs.md; do n=$(grep -cE '^## (Symptôme|Impact|Diagnostic|Remédiation|Escalade)$' "$f" 2> /dev/null); [ "$n" = 5 ] || echo "$f : ${n:-0} sections"; done; echo "fin"
    expect:
      equals: "fin"
hints:
  - "memo_build_info porte la version affichée par le service : MEMO_VERSION."
  - "Prometheus relit sa configuration et ses règles au redémarrage."
---

Ajoute le service `stats`, sa collecte, ses deux alertes et leurs fiches (voir le tableau des exigences dans la théorie).

Les vérifications interrogent Prometheus (la cible, les règles, leurs labels, annotations et expressions) et lisent tes fiches dans `runbooks/`.
