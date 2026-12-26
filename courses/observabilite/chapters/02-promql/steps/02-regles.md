---
title: Des règles d'enregistrement
points: 50
checks:
  - name: "Les règles sont valides (promtool)"
    run: |-
      docker compose exec -T prometheus promtool check rules /etc/prometheus/regles.yml
  - name: "Prometheus a chargé les trois règles"
    run: |-
      curl -s http://127.0.0.1:9090/api/v1/rules | grep -oE '"name":"memo:(requetes:taux5m|erreurs:ratio5m|latence:p95_5m)"' | sort -u | wc -l
    expect:
      equals: "3"
  - name: "La règle du trafic produit des valeurs"
    run: |-
      curl -sG http://127.0.0.1:9090/api/v1/query --data-urlencode 'query=memo:requetes:taux5m' | python3 -c "import json,sys; print(len(json.load(sys.stdin)['data']['result']))"
    expect:
      gt: 0
hints:
  - "rule_files se déclare dans prometheus.yml, au même niveau que scrape_configs."
  - "Dans Prometheus : Status › Rule health montre chaque règle et sa dernière erreur."
---

Les règles, dans `prometheus/regles.yml` :

```yaml
groups:
  - name: memo
    rules:
      - record: memo:requetes:taux5m
        expr: sum by (route) (rate(memo_http_requests_total[5m]))

      - record: memo:erreurs:ratio5m
        expr: |
          sum(rate(memo_http_requests_total{code=~"5.."}[5m]))
            / sum(rate(memo_http_requests_total[5m]))

      - record: memo:latence:p95_5m
        expr: histogram_quantile(0.95, sum by (le) (rate(memo_http_request_duration_seconds_bucket[5m])))
```

Déclare-les dans `prometheus/prometheus.yml`, qui devient :

```yaml
global:
  scrape_interval: 5s
  evaluation_interval: 5s

rule_files:
  - regles.yml

scrape_configs:
  - job_name: memo
    static_configs:
      - targets: ["memo:8080"]
        labels:
          environnement: lab
```

```bash
docker compose exec prometheus promtool check rules /etc/prometheus/regles.yml
docker compose restart prometheus
```

Dans Prometheus, **Status › Rule health** liste les trois règles ; la requête `memo:requetes:taux5m` donne directement le trafic par route.
