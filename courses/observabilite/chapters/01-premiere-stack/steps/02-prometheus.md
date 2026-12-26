---
title: Prometheus collecte Mémo
points: 35
checks:
  - name: "Prometheus répond sur le port 9090"
    run: |-
      curl -s http://127.0.0.1:9090/-/ready
    expect:
      contains: "Ready"
  - name: "La cible memo est en bonne santé (up = 1)"
    run: |-
      curl -sG http://127.0.0.1:9090/api/v1/query --data-urlencode 'query=up{job="memo"}'
    expect:
      matches: "\"value\":\\[[0-9.]+,\"1\"\\]"
  - name: "Prometheus a enregistré des requêtes de Mémo"
    run: |-
      curl -sG http://127.0.0.1:9090/api/v1/query --data-urlencode 'query=max_over_time(sum(memo_http_requests_total)[7d:5m])' | python3 -c "import json,sys; r=json.load(sys.stdin)['data']['result']; print(r[0]['value'][1] if r else 0)"
    expect:
      gt: 0
hints:
  - "Dans Prometheus : Status › Target health montre l'état de chaque cible et sa dernière erreur."
  - "Dans le réseau de Compose, Prometheus joint Mémo par son nom de service : memo:8080."
---

La configuration de Prometheus, `prometheus/prometheus.yml` :

```yaml
global:
  scrape_interval: 5s        # toutes les 5 secondes : idéal pour apprendre (15 à 60 s en production)
  evaluation_interval: 5s

scrape_configs:
  - job_name: memo
    static_configs:
      - targets: ["memo:8080"]
```

Remplace `compose.yaml` pour ajouter Prometheus :

```yaml
services:
  memo:
    build: ./app
    ports:
      - "8080:8080"
    restart: unless-stopped

  prometheus:
    image: prom/prometheus:v3.16.0
    command:
      - --config.file=/etc/prometheus/prometheus.yml
      - --storage.tsdb.retention.time=7d
    volumes:
      - ./prometheus:/etc/prometheus:ro
      - prometheus_data:/prometheus
    ports:
      - "9090:9090"
    restart: unless-stopped

volumes:
  prometheus_data:
```

```bash
mkdir -p prometheus
docker compose up -d
```

Ouvre http://127.0.0.1:9090 : **Status › Target health** montre la cible `memo` en vert. Dans l'onglet **Query**, essaie `up`, puis `memo_http_requests_total`.

Génère un peu de trafic avec un petit script, `charge.sh` :

```bash
#!/usr/bin/env bash
# Du trafic pour Mémo : des lectures, quelques écritures, en boucle (Ctrl+C pour arrêter)
for i in $(seq 1 "${1:-200}"); do
  curl -s -o /dev/null http://127.0.0.1:8080/notes
  if (( i % 10 == 0 )); then
    curl -s -o /dev/null -X POST -d "{\"texte\": \"note $i\"}" http://127.0.0.1:8080/notes
  fi
  sleep 0.1
done
```

```bash
chmod +x charge.sh
./charge.sh 200
```
