---
title: Trouver les requêtes lentes et en erreur
points: 20
checks:
  - name: "TraceQL trouve des requêtes de plus de 500 ms"
    run: |-
      curl -sG http://127.0.0.1:3200/api/search --data-urlencode 'q={ resource.service.name = "memo" && duration > 500ms }' --data-urlencode "start=$(( $(date +%s) - 86400 ))" --data-urlencode "end=$(( $(date +%s) + 60 ))" --data-urlencode 'limit=5' | python3 -c "import json, sys; print(len(json.load(sys.stdin).get('traces') or []))"
    expect:
      gt: 0
  - name: "… et des requêtes en erreur"
    run: |-
      curl -sG http://127.0.0.1:3200/api/search --data-urlencode 'q={ resource.service.name = "memo" && status = error }' --data-urlencode "start=$(( $(date +%s) - 86400 ))" --data-urlencode "end=$(( $(date +%s) + 60 ))" --data-urlencode 'limit=5' | python3 -c "import json, sys; print(len(json.load(sys.stdin).get('traces') or []))"
    expect:
      gt: 0
  - name: "requetes.traceql garde tes deux requêtes"
    run: |-
      grep -c -e "duration" -e "status" requetes.traceql
    expect:
      gt: 1
  - name: "Mémo est revenu à la normale (mode chaos désactivé)"
    run: |-
      curl -s http://127.0.0.1:8080/chaos
    expect:
      contains: '"taux_erreur": 0.0'
hints:
  - "Dans TraceQL, les durées s'écrivent avec leur unité : 500ms, 1s."
  - "status = error : le span de la requête est marqué en erreur pour toute réponse 5xx."
---

Provoque de la lenteur et des erreurs, comme au chapitre 5 :

```bash
curl -s -X POST -d '{"latence_ms": 800, "taux_erreur": 0.3}' http://127.0.0.1:8080/chaos
./charge.sh 60
curl -s -X POST -d '{}' http://127.0.0.1:8080/chaos      # retour à la normale
```

Dans Grafana, **Explore** → **Tempo** → **TraceQL**, essaie tes deux requêtes, puis garde-les dans `requetes.traceql` :

```traceql
{ resource.service.name = "memo" && duration > 500ms }
{ resource.service.name = "memo" && status = error }
```

Ouvre une trace lente : le span `chaos` occupe presque toute la durée. C'est exactement ce que les traces apportent : pas seulement « c'est lent », mais **où**.
