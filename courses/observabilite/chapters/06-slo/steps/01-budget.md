---
title: Le SLI et le budget d'erreur
points: 40
checks:
  - name: "Les règles du SLO sont valides et chargées"
    run: |-
      docker compose exec -T prometheus promtool check rules /etc/prometheus/slo.yml > /dev/null && curl -s http://127.0.0.1:9090/api/v1/rules | grep -o '"name":"memo:slo:[a-z0-9_:]*"' | sort -u | wc -l
    expect:
      gt: 4
  - name: "Le budget d'erreur restant est calculé (une valeur au plus égale à 1)"
    run: |-
      curl -sG http://127.0.0.1:9090/api/v1/query --data-urlencode 'query=memo:slo:budget_restant' | python3 -c "import json,sys; r=json.load(sys.stdin)['data']['result']; v=float(r[0]['value'][1]) if r else 9; print('ok' if v <= 1 else 'absent')"
    expect:
      equals: "ok"
hints:
  - "Le ratio d'erreurs s'enregistre sur plusieurs fenêtres : 5m, 30m, 1h, 6h et 30d."
  - "Avec peu d'historique, le budget sur 30 jours se calcule sur les données disponibles."
---

Les règles du SLO, `prometheus/slo.yml` : le ratio d'erreurs sur plusieurs fenêtres, puis le budget restant (objectif : 99 %, donc 1 % d'erreurs permis).

```yaml
groups:
  - name: memo-slo
    rules:
      - record: memo:slo:ratio_erreurs_5m
        expr: sum(rate(memo_http_requests_total{code=~"5.."}[5m])) / sum(rate(memo_http_requests_total[5m]))
      - record: memo:slo:ratio_erreurs_30m
        expr: sum(rate(memo_http_requests_total{code=~"5.."}[30m])) / sum(rate(memo_http_requests_total[30m]))
      - record: memo:slo:ratio_erreurs_1h
        expr: sum(rate(memo_http_requests_total{code=~"5.."}[1h])) / sum(rate(memo_http_requests_total[1h]))
      - record: memo:slo:ratio_erreurs_6h
        expr: sum(rate(memo_http_requests_total{code=~"5.."}[6h])) / sum(rate(memo_http_requests_total[6h]))
      - record: memo:slo:ratio_erreurs_30d
        expr: sum(increase(memo_http_requests_total{code=~"5.."}[30d])) / sum(increase(memo_http_requests_total[30d]))

      # 1 = budget intact, 0 = épuisé, négatif = SLO non tenu
      - record: memo:slo:budget_restant
        expr: 1 - (memo:slo:ratio_erreurs_30d / 0.01)
```

Ajoute `slo.yml` à la liste `rule_files` de `prometheus/prometheus.yml` :

```yaml
rule_files:
  - regles.yml
  - alertes.yml
  - slo.yml
```

```bash
docker compose exec prometheus promtool check rules /etc/prometheus/slo.yml
docker compose restart prometheus
```

Interroge `memo:slo:budget_restant` dans Prometheus : les erreurs provoquées au chapitre 5 ont déjà consommé une part du budget. Ajoute un panneau « Budget d'erreur restant » à ton tableau de bord, si tu veux (unité `percentunit`).
