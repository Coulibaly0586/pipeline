---
title: Le tableau de bord de Mémo, versionné
points: 45
checks:
  - name: "Le tableau de bord memo est chargé depuis le fichier"
    run: |-
      set -a; . ./.env; curl -s -u "admin:$GRAFANA_ADMIN_PASSWORD" http://127.0.0.1:3000/api/dashboards/uid/memo
    expect:
      contains: "\"provisioned\":true"
  - name: "Il montre le trafic, les erreurs, la latence et les notes"
    run: |-
      set -a; . ./.env; curl -s -u "admin:$GRAFANA_ADMIN_PASSWORD" http://127.0.0.1:3000/api/dashboards/uid/memo | grep -o '"expr":"[^"]*"' | grep -c -e "memo:requetes:taux5m" -e "memo:erreurs:ratio5m" -e "memo:latence:p95_5m" -e "memo_notes"
    expect:
      equals: "4"
hints:
  - "Le fournisseur de tableaux de bord lit le dossier monté dans le conteneur : /var/lib/grafana/dashboards."
  - "Un JSON invalide est ignoré : docker compose logs grafana le signale."
---

Le fournisseur, `grafana/provisioning/dashboards/fournisseur.yml`, dit à Grafana où lire les tableaux de bord :

```yaml
apiVersion: 1
providers:
  - name: memo
    folder: Mémo
    type: file
    allowUiUpdates: false
    options:
      path: /var/lib/grafana/dashboards
```

Le tableau de bord, `grafana/dashboards/memo.json` : les quatre signaux, à partir des règles du chapitre 2.

```json
{
  "uid": "memo",
  "title": "Mémo",
  "schemaVersion": 41,
  "refresh": "10s",
  "time": { "from": "now-30m", "to": "now" },
  "panels": [
    {
      "id": 1, "type": "stat", "title": "Erreurs (5xx)",
      "gridPos": { "x": 0, "y": 0, "w": 6, "h": 5 },
      "datasource": { "type": "prometheus", "uid": "prometheus" },
      "targets": [{ "refId": "A", "expr": "memo:erreurs:ratio5m" }],
      "fieldConfig": { "defaults": { "unit": "percentunit", "decimals": 1 }, "overrides": [] }
    },
    {
      "id": 2, "type": "stat", "title": "Notes enregistrées",
      "gridPos": { "x": 6, "y": 0, "w": 6, "h": 5 },
      "datasource": { "type": "prometheus", "uid": "prometheus" },
      "targets": [{ "refId": "A", "expr": "memo_notes" }],
      "fieldConfig": { "defaults": { "unit": "short" }, "overrides": [] }
    },
    {
      "id": 3, "type": "timeseries", "title": "Trafic par route",
      "gridPos": { "x": 0, "y": 5, "w": 12, "h": 8 },
      "datasource": { "type": "prometheus", "uid": "prometheus" },
      "targets": [{ "refId": "A", "expr": "memo:requetes:taux5m", "legendFormat": "{{route}}" }],
      "fieldConfig": { "defaults": { "unit": "reqps" }, "overrides": [] }
    },
    {
      "id": 4, "type": "timeseries", "title": "Latence p95",
      "gridPos": { "x": 12, "y": 5, "w": 12, "h": 8 },
      "datasource": { "type": "prometheus", "uid": "prometheus" },
      "targets": [{ "refId": "A", "expr": "memo:latence:p95_5m" }],
      "fieldConfig": { "defaults": { "unit": "s" }, "overrides": [] }
    }
  ]
}
```

```bash
python3 -m json.tool grafana/dashboards/memo.json > /dev/null && echo "JSON valide"
docker compose restart grafana
./charge.sh 1000 &
```

Dans Grafana : **Dashboards › Mémo › Mémo**. Provoque des erreurs et regarde le panneau rougir :

```bash
curl -s -X POST -d '{"taux_erreur": 0.3}' http://127.0.0.1:8080/chaos
# … puis, une fois observé :
curl -s -X POST -d '{}' http://127.0.0.1:8080/chaos
```
