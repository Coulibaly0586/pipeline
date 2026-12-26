---
title: Les règles d'alerte et Alertmanager
points: 30
checks:
  - name: "Les règles d'alerte sont valides (promtool)"
    run: |-
      docker compose exec -T prometheus promtool check rules /etc/prometheus/alertes.yml
  - name: "Prometheus a chargé les deux alertes de Mémo"
    run: |-
      curl -s http://127.0.0.1:9090/api/v1/rules?type=alert | grep -oE '"name":"(MemoInjoignable|MemoTropDErreurs)"' | sort -u | wc -l
    expect:
      equals: "2"
  - name: "Prometheus est relié à Alertmanager"
    run: |-
      curl -s http://127.0.0.1:9090/api/v1/alertmanagers
    expect:
      contains: "alertmanager:9093"
  - name: "Mailpit attend les e-mails (interface sur le port 8025)"
    run: |-
      curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8025/
    expect:
      equals: "200"
hints:
  - "Dans Prometheus : l'onglet Alerts montre chaque alerte, inactive, pending ou firing."
  - "docker compose logs alertmanager signale une configuration invalide."
---

Les alertes, `prometheus/alertes.yml` :

```yaml
groups:
  - name: memo-alertes
    rules:
      - alert: MemoInjoignable
        expr: up{job="memo"} == 0
        for: 1m
        labels:
          severity: critique
        annotations:
          summary: "Mémo ne répond plus"
          description: "Prometheus n'arrive plus à lire /metrics depuis 1 minute. Premier réflexe : docker compose ps, puis docker compose logs memo."

      - alert: MemoTropDErreurs
        expr: memo:erreurs:ratio5m > 0.05 and sum(rate(memo_http_requests_total[5m])) > 0.1
        for: 1m
        labels:
          severity: critique
        annotations:
          summary: "Plus de 5 % des requêtes de Mémo échouent"
          description: "{{ $value | humanizePercentage }} d'erreurs. Les logs : {service=\"memo\"} | json | code >= 500"
```

La configuration d'Alertmanager, `alertmanager/alertmanager.yml` : tout part par e-mail vers Mailpit.

```yaml
global:
  smtp_smarthost: mailpit:1025
  smtp_from: alertes@memo.lab
  smtp_require_tls: false   # Mailpit, serveur de test local ; en production : TLS obligatoire

route:
  receiver: equipe
  group_by: [alertname]
  group_wait: 10s
  group_interval: 1m
  repeat_interval: 4h

receivers:
  - name: equipe
    email_configs:
      - to: equipe@memo.lab
        send_resolved: true
```

`prometheus/prometheus.yml` déclare les alertes et Alertmanager :

```yaml
global:
  scrape_interval: 5s
  evaluation_interval: 5s

rule_files:
  - regles.yml
  - alertes.yml

alerting:
  alertmanagers:
    - static_configs:
        - targets: ["alertmanager:9093"]

scrape_configs:
  - job_name: memo
    static_configs:
      - targets: ["memo:8080"]
        labels:
          environnement: lab
```

Ajoute les deux services à `compose.yaml`, sous `alloy` (même indentation) :

```yaml
  alertmanager:
    image: prom/alertmanager:v0.29.0
    command: ["--config.file=/etc/alertmanager/alertmanager.yml"]
    volumes:
      - ./alertmanager:/etc/alertmanager:ro
    ports:
      - "9093:9093"
    restart: unless-stopped

  mailpit:
    image: axllent/mailpit:v1.34.1
    ports:
      - "8025:8025"     # l'interface web ; le SMTP (1025) reste dans le réseau de Compose
    restart: unless-stopped
```

```bash
mkdir -p alertmanager
docker compose exec prometheus promtool check rules /etc/prometheus/alertes.yml
docker compose up -d
docker compose restart prometheus
```

Ouvre l'onglet **Alerts** de Prometheus (deux alertes, inactives), Alertmanager (http://127.0.0.1:9093) et Mailpit (http://127.0.0.1:8025).
