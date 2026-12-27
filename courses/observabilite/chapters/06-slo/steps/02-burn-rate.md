---
title: Alerter sur le burn rate, et le prouver par des tests
points: 40
checks:
  - name: "Les deux alertes de burn rate sont chargées"
    run: |-
      curl -s http://127.0.0.1:9090/api/v1/rules?type=alert | grep -o '"name":"MemoBudget[A-Za-z]*"' | sort -u | wc -l
    expect:
      equals: "2"
  - name: "Les tests unitaires des alertes passent (promtool test rules)"
    run: |-
      docker compose exec -T -w /etc/prometheus prometheus promtool test rules slo.test.yml
hints:
  - "Les tests rejouent des séries simulées : interval et values décrivent une série minute par minute."
  - "0+60x120 : part de 0, +60 à chaque intervalle, 120 fois."
---

Ajoute les deux alertes à la fin de `prometheus/slo.yml` (dans la même liste `rules:`) :

```yaml
      # Page : 2 % du budget brûlé en 1 h (burn rate 14,4 sur 5 min ET sur 1 h)
      - alert: MemoBudgetBruleVite
        expr: memo:slo:ratio_erreurs_5m > (14.4 * 0.01) and memo:slo:ratio_erreurs_1h > (14.4 * 0.01)
        for: 2m
        labels:
          severity: critique
        annotations:
          summary: "Mémo brûle son budget d'erreur 14 fois trop vite"
          description: "À ce rythme, le budget du mois est épuisé en 2 jours."

      # Ticket : 5 % du budget brûlé en 6 h (burn rate 6 sur 30 min ET sur 6 h)
      - alert: MemoBudgetBruleLentement
        expr: memo:slo:ratio_erreurs_30m > (6 * 0.01) and memo:slo:ratio_erreurs_6h > (6 * 0.01)
        for: 15m
        labels:
          severity: attention
        annotations:
          summary: "Mémo consomme son budget d'erreur plus vite que prévu"
          description: "À ce rythme, le budget du mois est épuisé en 5 jours."
```

Les tests, `prometheus/slo.test.yml` : 20 % d'erreurs pendant 2 h doivent déclencher la page ; 0,5 % d'erreurs (dans le budget) ne doit rien déclencher.

```yaml
rule_files:
  - slo.yml

evaluation_interval: 1m

tests:
  - name: 20 % d'erreurs pendant 2 heures
    interval: 1m
    input_series:
      - series: 'memo_http_requests_total{code="200"}'
        values: "0+48x120"
      - series: 'memo_http_requests_total{code="500"}'
        values: "0+12x120"
    alert_rule_test:
      - eval_time: 90m
        alertname: MemoBudgetBruleVite
        exp_alerts:
          - exp_labels:
              severity: critique
            exp_annotations:
              summary: "Mémo brûle son budget d'erreur 14 fois trop vite"
              description: "À ce rythme, le budget du mois est épuisé en 2 jours."

  - name: 0,5 % d'erreurs, dans le budget
    interval: 1m
    input_series:
      - series: 'memo_http_requests_total{code="200"}'
        values: "0+199x120"
      - series: 'memo_http_requests_total{code="500"}'
        values: "0+1x120"
    alert_rule_test:
      - eval_time: 90m
        alertname: MemoBudgetBruleVite
        exp_alerts: []
      - eval_time: 90m
        alertname: MemoBudgetBruleLentement
        exp_alerts: []
```

```bash
docker compose exec -w /etc/prometheus prometheus promtool test rules slo.test.yml
docker compose restart prometheus
```

Tu as maintenant toute la chaîne d'une équipe SRE : des métriques, un tableau de bord, les logs pour comprendre, des alertes qui préviennent, et un objectif chiffré qui dit quand ralentir pour fiabiliser. Il manque un signal : les **traces**, qui disent où passe le temps d'une requête.
