---
title: Collecter les logs de tous les conteneurs
points: 45
checks:
  - name: "Loki est prêt"
    run: |-
      curl -s http://127.0.0.1:3100/ready
    expect:
      contains: "ready"
  - name: "Les logs de Mémo arrivent dans Loki, avec le label service"
    run: |-
      curl -sG http://127.0.0.1:3100/loki/api/v1/query --data-urlencode 'query=sum(count_over_time({service="memo"}[7d]))' | python3 -c "import json,sys; r=json.load(sys.stdin)['data']['result']; print(r[0]['value'][1] if r else 0)"
    expect:
      gt: 0
  - name: "Le socket Docker est monté en lecture seule pour Alloy"
    run: |-
      docker compose config alloy | grep -A3 "docker.sock" | grep -c "read_only: true"
    expect:
      equals: "1"
hints:
  - "L'interface d'Alloy (http://127.0.0.1:12345) montre chaque composant et ses erreurs."
  - "Loki n'accepte pas une requête de logs seule en instantané : count_over_time en fait une métrique."
---

La configuration d'Alloy, `alloy/config.alloy` : découvrir les conteneurs, ajouter le label `service`, envoyer à Loki.

```alloy
// Les conteneurs de la machine, découverts par le socket Docker
discovery.docker "conteneurs" {
  host = "unix:///var/run/docker.sock"
}

// Le nom du service Compose devient le label « service »
discovery.relabel "compose" {
  targets = []
  rule {
    source_labels = ["__meta_docker_container_label_com_docker_compose_service"]
    target_label  = "service"
  }
}

// Lire la sortie de chaque conteneur
loki.source.docker "conteneurs" {
  host          = "unix:///var/run/docker.sock"
  targets       = discovery.docker.conteneurs.targets
  relabel_rules = discovery.relabel.compose.rules
  forward_to    = [loki.write.local.receiver]
}

loki.write "local" {
  endpoint {
    url = "http://loki:3100/loki/api/v1/push"
  }
}
```

Ajoute la source Loki dans `grafana/provisioning/datasources/sources.yml`, à la suite de Prometheus :

```yaml
  - name: Loki
    uid: loki
    type: loki
    url: http://loki:3100
    editable: false
```

Le `compose.yaml` complet, avec Loki et Alloy :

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

  grafana:
    image: grafana/grafana:13.3.2
    environment:
      GF_SECURITY_ADMIN_PASSWORD: ${GRAFANA_ADMIN_PASSWORD:?définis GRAFANA_ADMIN_PASSWORD dans .env}
      GF_ANALYTICS_REPORTING_ENABLED: "false"
    volumes:
      - ./grafana/provisioning:/etc/grafana/provisioning:ro
      - ./grafana/dashboards:/var/lib/grafana/dashboards:ro
      - grafana_data:/var/lib/grafana
    ports:
      - "3000:3000"
    depends_on: [prometheus]
    restart: unless-stopped

  loki:
    image: grafana/loki:3.7.11
    command: ["-config.file=/etc/loki/local-config.yaml"]   # configuration fournie : un seul nœud, disque local
    volumes:
      - loki_data:/loki
    ports:
      - "3100:3100"
    restart: unless-stopped

  alloy:
    image: grafana/alloy:v1.22.1
    command: ["run", "--server.http.listen-addr=0.0.0.0:12345", "/etc/alloy/config.alloy"]
    volumes:
      - ./alloy/config.alloy:/etc/alloy/config.alloy:ro
      - /var/run/docker.sock:/var/run/docker.sock:ro    # lecture seule : l'agent lit, il ne pilote rien
    ports:
      - "12345:12345"
    depends_on: [loki]
    restart: unless-stopped

volumes:
  prometheus_data:
  grafana_data:
  loki_data:
```

```bash
mkdir -p alloy
docker compose up -d
docker compose restart grafana      # relit les sources de données
./charge.sh 300
```

Vérifie dans Loki, puis dans Grafana (**Explore**, source **Loki**, requête `{service="memo"}`) :

```bash
curl -sG http://127.0.0.1:3100/loki/api/v1/query_range --data-urlencode 'query={service="memo"}' --data-urlencode 'limit=3'
```
