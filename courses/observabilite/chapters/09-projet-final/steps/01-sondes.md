---
title: Les sondes
points: 35
checks:
  - name: "Le service blackbox tourne dans la stack, en version 0.30.0"
    run: |-
      docker compose ps blackbox --format '{{.Image}} {{.State}}'
    expect:
      equals: "prom/blackbox-exporter:v0.30.0 running"
  - name: "La configuration de Prometheus reste valide (promtool)"
    run: |-
      docker compose exec -T prometheus promtool check config /etc/prometheus/prometheus.yml > /dev/null 2>&1 && echo valide
    expect:
      equals: "valide"
  - name: "Le job sondes sonde Mémo et Grafana, et les deux sondes réussissent"
    run: |-
      curl -sG http://127.0.0.1:9090/api/v1/query --data-urlencode 'query=probe_success{job="sondes"}' | python3 -c "import json, sys; r=json.load(sys.stdin)['data']['result']; print(sorted((x['metric'].get('instance'), x['value'][1]) for x in r))"
    expect:
      equals: "[('http://grafana:3000/api/health', '1'), ('http://memo:8080/sante', '1')]"
hints:
  - "Le label instance doit être l'adresse sondée : c'est le rôle du relabeling (__address__ → __param_target → instance, puis __address__ = blackbox:9115)."
  - "metrics_path: /probe et params: module: [http_2xx] dans le job sondes."
  - "Le module http_2xx se déclare dans le fichier de configuration du blackbox exporter, monté dans le conteneur."
---

**Ce qui est attendu :**

- un service Compose **`blackbox`** (`prom/blackbox-exporter:v0.30.0`), avec son fichier de configuration et un module HTTP qui attend une réponse 2xx ;
- un job Prometheus **`sondes`** qui le fait sonder **`http://memo:8080/sante`** et **`http://grafana:3000/api/health`** ;
- dans Prometheus, une série `probe_success` par adresse sondée, dont le label `instance` est **l'adresse sondée** (pas celle du blackbox exporter).
