---
title: Les requêtes essentielles
points: 30
checks:
  - name: "Mémo a reçu du trafic sur /notes (taux > 0 dans les 7 derniers jours)"
    run: |-
      curl -sG http://127.0.0.1:9090/api/v1/query --data-urlencode 'query=max_over_time(sum(rate(memo_http_requests_total{route="/notes"}[1m]))[7d:5m])' | python3 -c "import json,sys; r=json.load(sys.stdin)['data']['result']; print(r[0]['value'][1] if r else 0)"
    expect:
      gt: 0
  - name: "Le fichier requetes.promql garde tes trois requêtes"
    run: |-
      grep -c -e "rate(" -e "histogram_quantile" requetes.promql
    expect:
      gt: 2
hints:
  - "Lance ./charge.sh dans un autre terminal pendant que tu testes les requêtes."
  - "Une courbe vide avec rate() : la fenêtre est peut-être trop courte, ou il n'y a pas eu de trafic."
---

Lance du trafic dans un second terminal :

```bash
cd ~/memo-obs && ./charge.sh 3000
```

Dans l'onglet **Query** de Prometheus (vue **Graph**), essaie chaque requête, et lis ce qu'elle montre :

```promql
memo_http_requests_total
rate(memo_http_requests_total[1m])
sum by (route) (rate(memo_http_requests_total[5m]))
histogram_quantile(0.95, sum by (le) (rate(memo_http_request_duration_seconds_bucket[5m])))
time() - process_start_time_seconds
```

Garde les trois plus utiles dans un fichier `requetes.promql`, ton aide-mémoire :

```promql
# Trafic par route (requêtes par seconde)
sum by (route) (rate(memo_http_requests_total[5m]))

# Part des requêtes en erreur (5xx)
sum(rate(memo_http_requests_total{code=~"5.."}[5m])) / sum(rate(memo_http_requests_total[5m]))

# Latence : 95 % des requêtes sont plus rapides que…
histogram_quantile(0.95, sum by (le) (rate(memo_http_request_duration_seconds_bucket[5m])))
```

Provoque de la lenteur avec le mode chaos de Mémo, et regarde le p95 monter :

```bash
curl -s -X POST -d '{"latence_ms": 300}' http://127.0.0.1:8080/chaos
# … une minute plus tard, la courbe du p95 a bondi. Retour à la normale :
curl -s -X POST -d '{}' http://127.0.0.1:8080/chaos
```
