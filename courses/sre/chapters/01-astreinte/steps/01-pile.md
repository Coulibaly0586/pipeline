---
title: Mémo, Prometheus et ses règles
points: 40
checks:
  - name: "Prometheus lit les métriques de Mémo"
    run: |-
      curl -sG http://127.0.0.1:9090/api/v1/query --data-urlencode 'query=up{job="memo"}' | python3 -c "import json, sys; r=json.load(sys.stdin)['data']['result']; print(r[0]['value'][1] if r else 'absent')"
    expect:
      equals: "1"
  - name: "Les trois règles d'alerte sont chargées"
    run: |-
      curl -s http://127.0.0.1:9090/api/v1/rules | python3 -c "import json, sys; print(sorted(r['name'] for g in json.load(sys.stdin)['data']['groups'] for r in g['rules'] if r['type'] == 'alerting' and r['name'].startswith('Memo')))"
    expect:
      equals: "['MemoErreurs', 'MemoInjoignable', 'MemoLent']"
  - name: "Chaque règle a une gravité : critique ou avertissement"
    run: |-
      curl -s http://127.0.0.1:9090/api/v1/rules | python3 -c "import json, sys; print(sorted({r['labels'].get('severity', '?') for g in json.load(sys.stdin)['data']['groups'] for r in g['rules'] if r['type'] == 'alerting' and r['name'].startswith('Memo')}))"
    expect:
      equals: "['avertissement', 'critique']"
  - name: "Le bipeur répond"
    run: |-
      docker compose exec -T bipeur python3 -c "import urllib.request; print(urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:9000/essai', data=b'{}')).status)"
    expect:
      equals: "200"
hints:
  - "docker compose exec prometheus promtool check rules /etc/prometheus/alertes.yml : la règle fautive et la ligne."
  - "Mémo vient du cours Observabilité : celui qui a un mode chaos et des métriques."
---

Le dossier du lab, et Mémo observable (avec ses métriques et son mode chaos) :

```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/Coulibaly0586/pipeline.git /tmp/pipeline
git -C /tmp/pipeline sparse-checkout set projets/obs-memo
mkdir -p ~/memo-sre && cp -r /tmp/pipeline/projets/obs-memo ~/memo-sre/app && rm -rf /tmp/pipeline
cd ~/memo-sre && mkdir -p prometheus alertmanager bipeur
```

Le bipeur, `bipeur/bipeur.py` : il range chaque notification reçue, avec son canal (le chemin de l'URL).

```python
"""Un bipeur d'astreinte : reçoit les notifications d'Alertmanager et les range, une par ligne."""
import json
import os
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

FICHIER = os.environ.get("BIPEUR_FICHIER", "/bipeur/notifications.jsonl")


class Bipeur(BaseHTTPRequestHandler):
    def do_POST(self) -> None:  # noqa: N802
        corps = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        canal = self.path.strip("/") or "defaut"
        with open(FICHIER, "a", encoding="utf-8") as f:
            for a in corps.get("alerts", []):
                f.write(json.dumps({
                    "recu": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                    "canal": canal,
                    "statut": a["status"],
                    "alerte": a["labels"].get("alertname"),
                    "gravite": a["labels"].get("severity"),
                    "debut": a.get("startsAt"),
                    "fin": a.get("endsAt"),
                    "runbook": a.get("annotations", {}).get("runbook_url", ""),
                }, ensure_ascii=False) + "\n")
        print(f"{canal} : {len(corps.get('alerts', []))} alerte(s), {corps.get('status')}", flush=True)
        self.send_response(200)
        self.end_headers()

    def log_message(self, *args) -> None:
        pass


ThreadingHTTPServer(("0.0.0.0", 9000), Bipeur).serve_forever()
```

La configuration de Prometheus, `prometheus/prometheus.yml` :

```yaml
global:
  scrape_interval: 5s
  evaluation_interval: 5s      # lab : des alertes visibles vite

rule_files: [alertes.yml]

alerting:
  alertmanagers:
    - static_configs:
        - targets: [alertmanager:9093]

scrape_configs:
  - job_name: memo
    static_configs:
      - targets: [memo:8080]
```

Les règles, `prometheus/alertes.yml` : ce que voient les utilisateurs (Mémo absent, en erreur, lent), chacune avec sa gravité.

```yaml
groups:
  - name: memo
    rules:
      - alert: MemoInjoignable
        expr: up{job="memo"} == 0
        for: 30s
        labels:
          severity: critique
        annotations:
          summary: "Mémo ne répond plus"

      - alert: MemoErreurs
        expr: sum(rate(memo_http_requests_total{job="memo", code=~"5.."}[1m])) / sum(rate(memo_http_requests_total{job="memo"}[1m])) > 0.05
        for: 30s
        labels:
          severity: critique
        annotations:
          summary: "Plus de 5 % des requêtes de Mémo échouent"

      - alert: MemoLent
        expr: histogram_quantile(0.95, sum by (le) (rate(memo_http_request_duration_seconds_bucket{job="memo"}[1m]))) > 0.5
        for: 30s
        labels:
          severity: avertissement
        annotations:
          summary: "5 % des requêtes de Mémo prennent plus d'une demi-seconde"
```

Le fichier `compose.yaml` :

```yaml
services:
  memo:
    build: ./app
    ports:
      - "127.0.0.1:8080:8080"
    restart: unless-stopped

  prometheus:
    image: prom/prometheus:v3.16.0
    command: ["--config.file=/etc/prometheus/prometheus.yml"]
    volumes:
      - ./prometheus:/etc/prometheus:ro
    ports:
      - "127.0.0.1:9090:9090"
    restart: unless-stopped

  alertmanager:
    image: prom/alertmanager:v0.29.0
    command: ["--config.file=/etc/alertmanager/alertmanager.yml"]
    volumes:
      - ./alertmanager:/etc/alertmanager:ro
    ports:
      - "127.0.0.1:9093:9093"
    restart: unless-stopped

  bipeur:
    image: python:3.13-slim
    command: ["python3", "/bipeur/bipeur.py"]
    volumes:
      - ./bipeur:/bipeur
    restart: unless-stopped
```

Alertmanager a besoin d'une configuration pour démarrer : une première, minimale (l'étape suivante la remplace).

```bash
cat > alertmanager/alertmanager.yml <<'EOF'
route:
  receiver: personne
receivers:
  - name: personne
EOF
docker compose up -d --build
docker compose exec prometheus promtool check rules /etc/prometheus/alertes.yml
```

Dans Prometheus (http://localhost:9090), menu **Alerts** : les trois règles, au vert (`inactive`).
