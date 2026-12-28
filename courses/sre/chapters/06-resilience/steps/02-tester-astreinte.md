---
title: Tester la chaîne d'alerte elle-même
points: 40
checks:
  - name: "L'alerte de test TestAstreinte est arrivée sur le canal astreinte"
    run: |-
      python3 -c "import json; print(any(x['alerte'] == 'TestAstreinte' and x['canal'] == 'astreinte' for x in map(json.loads, open('bipeur/notifications.jsonl'))))"
    expect:
      equals: "True"
  - name: "La règle Watchdog est toujours active"
    run: |-
      curl -s http://127.0.0.1:9090/api/v1/alerts | python3 -c "import json, sys; print([a['state'] for a in json.load(sys.stdin)['data']['alerts'] if a['labels']['alertname'] == 'Watchdog'])"
    expect:
      equals: "['firing']"
  - name: "Watchdog arrive sur le canal veille, et jamais sur l'astreinte"
    run: |-
      python3 -c "import json; print(sorted({x['canal'] for x in map(json.loads, open('bipeur/notifications.jsonl')) if x['alerte'] == 'Watchdog'}))"
    expect:
      equals: "['veille']"
hints:
  - "La route de Watchdog doit être la première des routes enfants : sinon, une route plus générale la prendrait."
  - "amtool alert add attend des valeurs entre guillemets si elles contiennent des espaces."
---

**L'alerte de test**, comme à chaque relève d'astreinte : une fausse alerte critique, injectée directement dans Alertmanager.

```bash
cd ~/memo-sre
docker compose exec alertmanager amtool --alertmanager.url=http://127.0.0.1:9093 alert add \
  alertname=TestAstreinte severity=critique --annotation='summary="Test de la chaîne d astreinte"'
sleep 20
grep TestAstreinte bipeur/notifications.jsonl
```

**La veille** : une règle toujours vraie, à ajouter à la fin de `prometheus/alertes.yml`, dans un nouveau groupe :

```yaml
  - name: veille
    rules:
      - alert: Watchdog
        expr: vector(1)
        labels:
          severity: aucune
        annotations:
          summary: "La chaîne d'alerte fonctionne (cette alerte doit sonner en permanence)"
```

Elle part vers **son** canal, rappelée chaque minute. Dans `alertmanager/alertmanager.yml`, ajoute cette route **en tête** des `routes:` …

```yaml
    - matchers: ['alertname="Watchdog"']
      receiver: veille
      repeat_interval: 1m
```

… et ce receiver, à la fin de `receivers:` :

```yaml
  - name: veille
    webhook_configs:
      - url: http://bipeur:9000/veille
```

```bash
docker compose exec prometheus promtool check rules /etc/prometheus/alertes.yml
docker compose exec alertmanager amtool check-config /etc/alertmanager/alertmanager.yml
docker compose restart prometheus alertmanager
sleep 90
grep -c Watchdog bipeur/notifications.jsonl
```

En production, le canal `veille` est un service extérieur (Healthchecks.io, la fonction *dead man's snitch* d'un outil d'astreinte) qui alerte, lui, quand les rappels **cessent**.
