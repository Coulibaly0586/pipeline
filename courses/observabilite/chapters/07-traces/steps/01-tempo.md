---
title: Tempo et le collecteur
points: 30
checks:
  - name: "Tempo est prêt"
    run: |-
      curl -s http://127.0.0.1:3200/ready
    expect:
      contains: "ready"
  - name: "Alloy reçoit l'OTLP et l'envoie à Tempo"
    run: |-
      grep -cE 'otelcol\.(receiver\.otlp|exporter\.otlp) ' alloy/config.alloy
    expect:
      equals: "2"
  - name: "Grafana a la source de données Tempo"
    run: |-
      set -a; . ./.env; curl -s -u "admin:$GRAFANA_ADMIN_PASSWORD" http://127.0.0.1:3000/api/datasources/uid/tempo | python3 -c "import json, sys; d=json.load(sys.stdin); print(d['type'], d['url'])"
    expect:
      equals: "tempo http://tempo:3200"
hints:
  - "Tempo répond « Ingester not ready » quelques secondes après son démarrage : patiente."
  - "docker compose logs alloy montre une erreur de syntaxe de config.alloy."
---

La configuration de Tempo, `tempo/tempo.yaml` : un seul processus, les traces reçues en OTLP/gRPC, stockées sur le disque.

```yaml
stream_over_http_enabled: true
server:
  http_listen_port: 3200
distributor:
  receivers:
    otlp:
      protocols:
        grpc:
          endpoint: "0.0.0.0:4317"
storage:
  trace:
    backend: local
    wal:
      path: /var/tempo/wal
    local:
      path: /var/tempo/blocks
usage_report:
  reporting_enabled: false
```

Le service, dans `compose.yaml` (avant `volumes:`) :

```yaml
  tempo:
    image: grafana/tempo:3.1.2
    command: ["-target=all", "-config.file=/etc/tempo/tempo.yaml"]
    volumes:
      - ./tempo:/etc/tempo:ro
      - tempo_data:/var/tempo
    ports:
      - "3200:3200"   # l'API (TraceQL) ; l'OTLP reste dans le réseau de Compose
    restart: unless-stopped
```

et son volume, sous `volumes:` à la fin du fichier :

```yaml
  tempo_data:
```

Le collecteur : ajoute à `alloy/config.alloy` un récepteur OTLP (ce que Mémo enverra) et un exportateur vers Tempo :

```alloy
// Les traces des applications, reçues en OTLP/HTTP
otelcol.receiver.otlp "applications" {
  http {
    endpoint = "0.0.0.0:4318"
  }
  output {
    traces = [otelcol.exporter.otlp.tempo.input]
  }
}

// … et envoyées à Tempo, en OTLP/gRPC dans le réseau de Compose
otelcol.exporter.otlp "tempo" {
  client {
    endpoint = "tempo:4317"
    tls {
      insecure = true
    }
  }
}
```

La source de données, à la fin de `grafana/provisioning/datasources/sources.yml` :

```yaml
  - name: Tempo
    uid: tempo
    type: tempo
    url: http://tempo:3200
    editable: false
```

```bash
mkdir -p tempo
docker compose up -d
docker compose restart alloy grafana
curl -s http://127.0.0.1:3200/ready
```
