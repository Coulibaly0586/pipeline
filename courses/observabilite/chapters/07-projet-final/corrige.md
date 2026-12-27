Une solution possible : celle du banc d'essai, appliquée et vérifiée automatiquement à chaque modification du cours. La tienne peut être différente et tout aussi juste : ce sont les vérifications qui comptent.

## Les choix importants

- Le relabeling passe l'adresse en paramètre `target`, la garde comme `instance`, et envoie la collecte au blackbox exporter.
- Le test unitaire vérifie l'alerte avant (rien) et après la minute d'échec (déclenchée).
- Le tableau de bord est un fichier JSON avec `"uid": "sondes"`, provisionné comme celui de Mémo.

## Les fichiers

`blackbox/blackbox.yml` :

```yaml
# Configuration du blackbox exporter (solution de référence du projet final Observabilité)
modules:
  http_2xx:
    prober: http
    timeout: 5s
    http:
      valid_status_codes: []   # vide = toute réponse 2xx
      method: GET
```

`compose.yaml (service ajouté)` :

```yaml
  blackbox:
    image: prom/blackbox-exporter:v0.30.0
    command:
      - --config.file=/etc/blackbox/blackbox.yml
    volumes:
      - ./blackbox:/etc/blackbox:ro
    restart: unless-stopped
```

`prometheus/prometheus.yml (job ajouté)` :

```yaml

  - job_name: sondes
    metrics_path: /probe
    params:
      module: [http_2xx]
    static_configs:
      - targets:
          - http://memo:8080/sante
          - http://grafana:3000/api/health
    relabel_configs:
      - source_labels: [__address__]
        target_label: __param_target
      - source_labels: [__param_target]
        target_label: instance
      - target_label: __address__
        replacement: blackbox:9115
```

`prometheus/sondes.yml` :

```yaml
groups:
  - name: sondes
    rules:
      - alert: SondeEnEchec
        expr: probe_success{job="sondes"} == 0
        for: 1m
        labels:
          severity: critique
        annotations:
          summary: "La sonde de {{ $labels.instance }} échoue"
          description: "Vu de l'extérieur, {{ $labels.instance }} ne répond plus correctement depuis 1 minute."
```

`prometheus/sondes.test.yml` :

```yaml
rule_files:
  - sondes.yml

evaluation_interval: 15s

tests:
  - interval: 15s
    input_series:
      - series: 'probe_success{job="sondes", instance="http://memo:8080/sante"}'
        values: "1 1 0 0 0 0 0 0 0"
    alert_rule_test:
      - eval_time: 30s
        alertname: SondeEnEchec
        exp_alerts: []
      - eval_time: 2m
        alertname: SondeEnEchec
        exp_alerts:
          - exp_labels:
              severity: critique
              job: sondes
              instance: http://memo:8080/sante
            exp_annotations:
              summary: "La sonde de http://memo:8080/sante échoue"
              description: "Vu de l'extérieur, http://memo:8080/sante ne répond plus correctement depuis 1 minute."
```

`grafana/dashboards/sondes.json` :

```json
{
  "uid": "sondes",
  "title": "Sondes de l'extérieur",
  "schemaVersion": 39,
  "time": {
    "from": "now-1h",
    "to": "now"
  },
  "refresh": "10s",
  "panels": [
    {
      "id": 1,
      "type": "stat",
      "title": "État des sondes",
      "gridPos": {
        "x": 0,
        "y": 0,
        "w": 12,
        "h": 6
      },
      "datasource": {
        "type": "prometheus",
        "uid": "prometheus"
      },
      "targets": [
        {
          "refId": "A",
          "expr": "probe_success{job=\"sondes\"}",
          "legendFormat": "{{instance}}",
          "datasource": {
            "type": "prometheus",
            "uid": "prometheus"
          }
        }
      ],
      "fieldConfig": {
        "defaults": {
          "mappings": [
            {
              "type": "value",
              "options": {
                "0": {
                  "text": "en échec",
                  "color": "red"
                },
                "1": {
                  "text": "ok",
                  "color": "green"
                }
              }
            }
          ],
          "thresholds": {
            "mode": "absolute",
            "steps": [
              {
                "color": "red",
                "value": null
              },
              {
                "color": "green",
                "value": 1
              }
            ]
          }
        },
        "overrides": []
      }
    },
    {
      "id": 2,
      "type": "timeseries",
      "title": "Durée des sondes",
      "gridPos": {
        "x": 12,
        "y": 0,
        "w": 12,
        "h": 6
      },
      "datasource": {
        "type": "prometheus",
        "uid": "prometheus"
      },
      "targets": [
        {
          "refId": "A",
          "expr": "probe_duration_seconds{job=\"sondes\"}",
          "legendFormat": "{{instance}}",
          "datasource": {
            "type": "prometheus",
            "uid": "prometheus"
          }
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "s"
        },
        "overrides": []
      }
    }
  ]
}
```
