---
title: Les liens dans Grafana
points: 30
checks:
  - name: "Loki : un derived field reconnaît le trace_id et pointe vers Tempo"
    run: |-
      set -a; . ./.env; curl -s -u "admin:$GRAFANA_ADMIN_PASSWORD" http://127.0.0.1:3000/api/datasources/uid/loki | python3 -c "import json, re, sys; f=(json.load(sys.stdin).get('jsonData') or {}).get('derivedFields') or [{}]; m=re.search(f[0].get('matcherRegex', '^$'), '{\"trace_id\": \"0af7651916cd43dd8448eb211c80319c\"}'); print(f[0].get('datasourceUid'), m.group(1) if m and m.groups() else None)"
    expect:
      equals: "tempo 0af7651916cd43dd8448eb211c80319c"
  - name: "Tempo : chaque trace mène à ses logs dans Loki"
    run: |-
      set -a; . ./.env; curl -s -u "admin:$GRAFANA_ADMIN_PASSWORD" http://127.0.0.1:3000/api/datasources/uid/tempo | python3 -c "import json, sys; print((json.load(sys.stdin).get('jsonData') or {}).get('tracesToLogsV2', {}).get('datasourceUid'))"
    expect:
      equals: "loki"
hints:
  - "matcherRegex doit capturer l'identifiant dans un groupe : \"trace_id\": \"(\\w+)\"."
  - "url: '$${__value.raw}' dans le derived field : le double $ évite que Grafana le prenne pour une variable d'environnement."
  - "Les sources de données sont relues au redémarrage de Grafana."
---

Dans `grafana/provisioning/datasources/sources.yml`, complète la source **Loki** : un *derived field* qui reconnaît le `trace_id` d'une ligne et en fait un lien vers Tempo.

```yaml
  - name: Loki
    uid: loki
    type: loki
    url: http://loki:3100
    editable: false
    jsonData:
      derivedFields:
        - name: Trace
          matcherRegex: '"trace_id":\s*"(\w+)"'
          url: '$${__value.raw}'
          datasourceUid: tempo
```

Et la source **Tempo** : de chaque trace vers les logs de Mémo, pendant la durée de la trace.

```yaml
  - name: Tempo
    uid: tempo
    type: tempo
    url: http://tempo:3200
    editable: false
    jsonData:
      tracesToLogsV2:
        datasourceUid: loki
        spanStartTimeShift: "-1m"
        spanEndTimeShift: "1m"
        filterByTraceID: true
```

```bash
docker compose restart grafana
```

Dans **Explore** → **Loki**, chaque ligne de Mémo a maintenant un bouton **Tempo** ; dans une trace, chaque span a un bouton **Logs**.
