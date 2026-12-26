---
title: Grafana et sa source Prometheus, par fichier
points: 35
checks:
  - name: "Le mot de passe administrateur est dans .env, lisible par toi seul"
    run: |-
      stat -c %a .env && grep -c "^GRAFANA_ADMIN_PASSWORD=.\{16,\}" .env
    expect:
      matches: "^600\\s+1$"
  - name: "Grafana répond, et refuse le mot de passe par défaut"
    run: |-
      curl -s -o /dev/null -w "%{http_code}" -u admin:admin http://127.0.0.1:3000/api/datasources
    expect:
      equals: "401"
  - name: "La source de données Prometheus est déclarée par fichier (uid prometheus)"
    run: |-
      set -a; . ./.env; curl -s -u "admin:$GRAFANA_ADMIN_PASSWORD" http://127.0.0.1:3000/api/datasources/uid/prometheus
    expect:
      contains: "\"readOnly\":true"
hints:
  - "Une source provisionnée est en lecture seule dans l'interface : readOnly vaut true."
  - "docker compose logs grafana signale une erreur dans les fichiers de provisioning."
---

Le mot de passe de l'administrateur, dans un fichier `.env` que Compose lit tout seul :

```bash
cd ~/memo-obs
echo "GRAFANA_ADMIN_PASSWORD=$(openssl rand -hex 16)" > .env
chmod 600 .env
```

La source de données, `grafana/provisioning/datasources/sources.yml` :

```yaml
apiVersion: 1
datasources:
  - name: Prometheus
    uid: prometheus
    type: prometheus
    url: http://prometheus:9090
    isDefault: true
    editable: false
```

Ajoute Grafana à `compose.yaml`, sous le service `prometheus` (même indentation), et son volume à la fin :

```yaml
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
```

```yaml
volumes:
  prometheus_data:
  grafana_data:
```

```bash
mkdir -p grafana/provisioning/datasources grafana/provisioning/dashboards grafana/dashboards
docker compose up -d
```

Ouvre http://127.0.0.1:3000, connecte-toi avec `admin` et le mot de passe de `.env` (`cat .env`). **Connections › Data sources** : Prometheus est là, en lecture seule. Essaie une requête dans **Explore**.
