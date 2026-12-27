---
title: Mémo envoie ses traces
points: 30
checks:
  - name: "Le SDK OpenTelemetry est installé dans l'image de Mémo"
    run: |-
      docker compose exec -T memo python3 -c "import opentelemetry.sdk, opentelemetry.exporter.otlp.proto.http; print('ok')"
    expect:
      equals: "ok"
  - name: "Tempo a reçu des traces du service memo"
    run: |-
      curl -sG http://127.0.0.1:3200/api/search --data-urlencode 'q={ resource.service.name = "memo" }' --data-urlencode "start=$(( $(date +%s) - 86400 ))" --data-urlencode "end=$(( $(date +%s) + 60 ))" --data-urlencode 'limit=20' | python3 -c "import json, sys; print(len(json.load(sys.stdin).get('traces') or []))"
    expect:
      gt: 0
  - name: "Les écritures ont leur propre span, enfant de la requête"
    run: |-
      curl -sG http://127.0.0.1:3200/api/search --data-urlencode 'q={ resource.service.name = "memo" && name = "écrire les notes" }' --data-urlencode "start=$(( $(date +%s) - 86400 ))" --data-urlencode "end=$(( $(date +%s) + 60 ))" --data-urlencode 'limit=5' | python3 -c "import json, sys; print(len(json.load(sys.stdin).get('traces') or []))"
    expect:
      gt: 0
hints:
  - "OTEL_EXPORTER_OTLP_ENDPOINT : l'adresse d'Alloy vue depuis Mémo, http://alloy:4318 (le SDK ajoute /v1/traces)."
  - "Les spans partent par lots, toutes les 5 secondes : attends un peu avant d'interroger Tempo."
  - "docker compose logs memo : chaque ligne a maintenant un trace_id si les traces sont actives."
---

Le code de Mémo sait produire des traces, mais seulement si le SDK OpenTelemetry est installé **et** si on lui donne une adresse où les envoyer. Sans ça, il fonctionne comme avant, sans dépendance.

Récupère la version instrumentée de Mémo :

```bash
cd ~/memo-obs
curl -fsSL https://raw.githubusercontent.com/Coulibaly0586/pipeline/main/projets/obs-memo/memo.py -o app/memo.py
grep -n "start_as_current_span" app/memo.py      # où naissent les spans
```

Dans `app/Dockerfile`, installe le SDK (versions fixes), juste avant la ligne `USER memo` :

```dockerfile
RUN pip install --no-cache-dir opentelemetry-sdk==1.46.1 opentelemetry-exporter-otlp-proto-http==1.46.1
```

Dans `compose.yaml`, donne à Mémo son nom de service et l'adresse du collecteur, sous `build: ./app` :

```yaml
    environment:
      OTEL_SERVICE_NAME: memo
      OTEL_EXPORTER_OTLP_ENDPOINT: http://alloy:4318
```

```bash
docker compose up -d --build memo
./charge.sh 100
docker compose logs --tail 3 memo      # un trace_id dans chaque ligne
sleep 10
curl -sG http://127.0.0.1:3200/api/search --data-urlencode 'q={ resource.service.name = "memo" }' --data-urlencode "start=$(( $(date +%s) - 86400 ))" --data-urlencode "end=$(( $(date +%s) + 60 ))" --data-urlencode 'limit=3'
```

Dans Grafana, **Explore** → source **Tempo** → onglet **Search**, puis ouvre une trace : la requête, et en dessous ses spans `lire les notes` et `écrire les notes`, avec leur durée.
